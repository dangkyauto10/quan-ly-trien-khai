import hashlib
import hmac
import json
import os
import urllib.parse
import urllib.request
import streamlit as st


def _pbkdf2_hex(password: str, salt_hex: str, iterations: int = 390000) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        str(password).encode("utf-8"),
        bytes.fromhex(str(salt_hex).strip()),
        iterations,
    ).hex()


def make_leader_secret_entry(password: str, role: str = "LANH_DAO", projects=None, active: bool = True) -> dict:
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
    src = secrets_obj if secrets_obj is not None else st.secrets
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


def reverse_geocode_address(lat, lon, timeout: float = 2.5) -> str:
    try:
        q = urllib.parse.urlencode({
            "lat": str(lat),
            "lon": str(lon),
            "format": "jsonv2",
            "accept-language": "vi",
        })
        req = urllib.request.Request(
            f"https://nominatim.openstreetmap.org/reverse?{q}",
            headers={"User-Agent": "TDV-QuanLyDuAn-CheckIn/1.0"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return str(data.get("display_name") or "").strip()[:240]
    except Exception:
        return ""


def gspread_col(col_1_based: int) -> str:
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
):
    if lat is None or lon is None:
        return {"updated": False, "reason": "no_gps"}
    maps_link = f"https://www.google.com/maps?q={lat},{lon}"
    address = reverse_geocode_address(lat, lon) if auto_address else ""

    ws = spreadsheet.worksheet("DANH_SACH_DIEM")
    values = ws.get_all_values()
    if len(values) < 2:
        return {"updated": False, "reason": "empty_sheet"}
    headers = values[0]
    col_map = {str(h).strip(): idx + 1 for idx, h in enumerate(headers)}
    c_pid = col_map.get("Mã điểm")
    c_proj = col_map.get("Mã dự án")
    c_addr = col_map.get("Địa chỉ chi tiết")
    c_lat = col_map.get("Vĩ độ")
    c_lng = col_map.get("Kinh độ")
    c_maps = col_map.get("Link Google Maps")
    c_note = col_map.get("Ghi chú")
    if not (c_pid and c_proj and c_lat and c_lng and c_maps):
        return {"updated": False, "reason": "missing_columns"}

    for row_idx, row in enumerate(values[1:], start=2):
        r_pid = row[c_pid - 1].strip() if len(row) >= c_pid else ""
        r_proj = row[c_proj - 1].strip() if len(row) >= c_proj else ""
        if r_pid == str(point_id).strip() and r_proj == str(project_id).strip():
            updates = []

            def _cell_val(col):
                return row[col - 1].strip() if len(row) >= col else ""

            if c_addr and address and (overwrite_existing or not _cell_val(c_addr)):
                updates.append((row_idx, c_addr, address))
            if overwrite_existing or not _cell_val(c_lat):
                updates.append((row_idx, c_lat, str(lat)))
            if overwrite_existing or not _cell_val(c_lng):
                updates.append((row_idx, c_lng, str(lon)))
            if overwrite_existing or not _cell_val(c_maps):
                updates.append((row_idx, c_maps, maps_link))

            if updates:
                spreadsheet.values_batch_update({
                    "valueInputOption": "USER_ENTERED",
                    "data": [
                        {
                            "range": f"DANH_SACH_DIEM!{gspread_col(col)}{r}:{gspread_col(col)}{r}",
                            "values": [[val]],
                        }
                        for r, col, val in updates
                    ],
                })
            if c_note:
                cur_note = _cell_val(c_note)
                tag = f"GPS {report_id}"
                if tag not in cur_note:
                    ws.update_cell(row_idx, c_note, f"{cur_note} ; {tag}".strip(" ;"))
            return {"updated": True, "row": r_idx, "maps_link": maps_link, "address": address}
    return {"updated": False, "reason": "point_not_found"}
