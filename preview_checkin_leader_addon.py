import hashlib
import hmac
import json
import urllib.parse
import urllib.request


def _pbkdf2_hex(password: str, salt_hex: str, iterations: int = 390000) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        str(password).encode("utf-8"),
        bytes.fromhex(str(salt_hex).strip()),
        iterations,
    ).hex()


def make_leader_secret_entry(password: str, role: str = "LANH_DAO", projects=None, active: bool = True) -> dict:
    import os
    salt = os.urandom(16).hex()
    digest = _pbkdf2_hex(password, salt)
    return {
        "role": role,
        "active": bool(active),
        "projects": list(projects) if projects is not None else ["*"],
        "salt": salt,
        "hash": digest,
    }


def authenticate_leader_account(username: str, password: str, secrets_obj=None):
    if secrets_obj is None:
        try:
            import streamlit as st
            src = st.secrets
        except Exception:
            src = {}
    else:
        src = secrets_obj
    accounts = src.get("leader_accounts", {})
    clean_user = str(username or "").strip().lower()
    if not clean_user or not password or not isinstance(accounts, dict):
        return None
    entry = accounts.get(clean_user)
    if not isinstance(entry, dict) or not entry.get("active", True):
        return None
    if str(entry.get("role", "LANH_DAO")).upper() != "LANH_DAO":
        return None
    salt = str(entry.get("salt", "")).strip()
    expected = str(entry.get("hash", "")).strip()
    if not salt or not expected:
        return None
    actual = _pbkdf2_hex(password, salt)
    if not hmac.compare_digest(actual, expected):
        return None
    projects = entry.get("projects", ["*"])
    if isinstance(projects, str):
        projects = [p.strip() for p in projects.split(",") if p.strip()]
    return {
        "username": clean_user,
        "role": "LANH_DAO",
        "projects": projects or ["*"],
        "read_only": True,
    }


def reverse_geocode_address(lat, lon, timeout: float = 2.5, fetcher=None) -> str:
    try:
        q = urllib.parse.urlencode({
            "lat": str(lat),
            "lon": str(lon),
            "format": "jsonv2",
            "accept-language": "vi",
        })
        url = f"https://nominatim.openstreetmap.org/reverse?{q}"
        if fetcher is not None:
            raw = fetcher(url, timeout)
        else:
            req = urllib.request.Request(url, headers={"User-Agent": "TDV-QuanLyDuAn-CheckIn/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
        data = json.loads(raw)
        return str(data.get("display_name") or "").strip()[:240]
    except Exception:
        return ""


def _gspread_col(col_1_based: int) -> str:
    result = ""
    while col_1_based > 0:
        col_1_based, rem = divmod(col_1_based - 1, 26)
        result = chr(65 + rem) + result
    return result


def sync_checkin_to_danh_sach_diem(
    spreadsheet,
    project_id: str,
    point_id: str,
    lat,
    lon,
    report_id: str,
    overwrite_existing: bool = False,
    auto_address: bool = True,
    fetcher=None,
) -> dict:
    if lat is None or lon is None:
        return {"updated": False, "reason": "no_gps"}

    maps_link = f"https://www.google.com/maps?q={lat},{lon}"
    address = reverse_geocode_address(lat, lon, fetcher=fetcher) if auto_address else ""

    ws = spreadsheet.worksheet("DANH_SACH_DIEM")
    values = ws.get_all_values()
    if not values or len(values) < 2:
        return {"updated": False, "reason": "empty_sheet"}

    headers = [str(h or "").strip() for h in values[0]]
    col_map = {h: idx for idx, h in enumerate(headers) if h}
    required_cols = ["Mã điểm", "Mã dự án", "Vĩ độ", "Kinh độ", "Link Google Maps"]
    for req_col in required_cols:
        if req_col not in col_map:
            return {"updated": False, "reason": f"missing_column:{req_col}"}

    target_point = str(point_id or "").strip()
    target_project = str(project_id or "").strip()

    for row_idx, row in enumerate(values[1:], start=2):
        padded = list(row) + [""] * max(0, len(headers) - len(row))
        cur_point = str(padded[col_map["Mã điểm"]]).strip()
        cur_project = str(padded[col_map["Mã dự án"]]).strip()
        if cur_point != target_point or cur_project != target_project:
            continue

        updates = []

        def _queue_if_needed(col_name: str, new_val: str, force: bool = False):
            if col_name not in col_map or not new_val:
                return
            c_idx = col_map[col_name]
            cur_val = str(padded[c_idx]).strip()
            if force or overwrite_existing or not cur_val:
                a1 = f"{_gspread_col(c_idx + 1)}{row_idx}"
                updates.append({"range": a1, "values": [[new_val]]})

        _queue_if_needed("Địa chỉ chi tiết", address)
        _queue_if_needed("Vĩ độ", str(lat))
        _queue_if_needed("Kinh độ", str(lon))
        _queue_if_needed("Link Google Maps", maps_link)

        if "Ghi chú" in col_map:
            note_idx = col_map["Ghi chú"]
            cur_note = str(padded[note_idx]).strip()
            tag = f"GPS {report_id}"
            if tag not in cur_note:
                new_note = f"{cur_note} ; {tag}".strip(" ;")
                a1 = f"{_gspread_col(note_idx + 1)}{row_idx}"
                updates.append({"range": a1, "values": [[new_note]]})

        if updates:
            ws.batch_update(updates, value_input_option="RAW")

        return {
            "updated": bool(updates),
            "row": row_idx,
            "maps_link": maps_link,
            "address": address,
        }

    return {"updated": False, "reason": "point_not_found"}
