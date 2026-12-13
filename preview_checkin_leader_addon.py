import hashlib
import hmac
import json
import unicodedata
import urllib.parse
import urllib.request


LEADER_SHEET_NAME = "TAI_KHOAN_LANH_DAO"
LEADER_SHEET_HEADERS = [
    "Tên đăng nhập",
    "Họ tên / Chức danh",
    "Dự án được xem",
    "Trạng thái",
    "Salt",
    "Hash",
    "Cập nhật lúc",
    "Người cập nhật",
    "Ghi chú",
]



def _norm_leader_key(val: str) -> str:
    return unicodedata.normalize("NFC", str(val or "").strip()).casefold()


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


def _parse_projects_field(raw_val) -> list:
    if isinstance(raw_val, list):
        cleaned = [str(p).strip() for p in raw_val if str(p).strip()]
        return cleaned or ["*"]
    text = str(raw_val or "").strip()
    if not text or text == "*":
        return ["*"]
    cleaned = [p.strip() for p in text.split(",") if p.strip()]
    return cleaned or ["*"]


def _cached_leader_values(spreadsheet_id: str, _spreadsheet) -> list:
    import time
    try:
        import streamlit as st
        cache = st.session_state.get("_leader_rows_cache")
        now_ts = time.time()
        if (
            isinstance(cache, dict)
            and cache.get("sid") == spreadsheet_id
            and (now_ts - float(cache.get("ts", 0))) < 45.0
        ):
            return cache.get("values", [])
        ws = _spreadsheet.worksheet(LEADER_SHEET_NAME)
        vals = ws.get_all_values()
        st.session_state["_leader_rows_cache"] = {"sid": spreadsheet_id, "ts": now_ts, "values": vals}
        return vals
    except Exception:
        try:
            ws = _spreadsheet.worksheet(LEADER_SHEET_NAME)
            return ws.get_all_values()
        except Exception:
            return []


def _clear_leader_cache():
    try:
        import streamlit as st
        st.session_state.pop("_leader_rows_cache", None)
    except Exception:
        pass


def _read_leader_sheet_rows(spreadsheet) -> list:
    if spreadsheet is None:
        return []
    try:
        sid = str(getattr(spreadsheet, "id", "") or "default")
        values = _cached_leader_values(sid, spreadsheet)
    except Exception:
        return []
    if not values or len(values) < 2:
        return []
    headers = [str(h or "").strip() for h in values[0]]
    col_map = {h: idx for idx, h in enumerate(headers) if h}
    records = []
    for row_idx, row in enumerate(values[1:], start=2):
        padded = list(row) + [""] * max(0, len(headers) - len(row))
        uname = unicodedata.normalize("NFC", str(padded[col_map["Tên đăng nhập"]] if "Tên đăng nhập" in col_map else "").strip())
        if not uname:
            continue
        records.append({
            "_row": row_idx,
            "username": uname,
            "display_name": str(padded[col_map["Họ tên / Chức danh"]] if "Họ tên / Chức danh" in col_map else "").strip(),
            "projects_raw": str(padded[col_map["Dự án được xem"]] if "Dự án được xem" in col_map else "*").strip() or "*",
            "status": str(padded[col_map["Trạng thái"]] if "Trạng thái" in col_map else "").strip(),
            "salt": str(padded[col_map["Salt"]] if "Salt" in col_map else "").strip(),
            "hash": str(padded[col_map["Hash"]] if "Hash" in col_map else "").strip(),
            "updated_at": str(padded[col_map["Cập nhật lúc"]] if "Cập nhật lúc" in col_map else "").strip(),
            "updated_by": str(padded[col_map["Người cập nhật"]] if "Người cập nhật" in col_map else "").strip(),
            "note": str(padded[col_map["Ghi chú"]] if "Ghi chú" in col_map else "").strip(),
        })
    return records


def _ensure_leader_sheet(spreadsheet):
    try:
        ws = spreadsheet.worksheet(LEADER_SHEET_NAME)
        values = ws.get_all_values()
        if not values:
            ws.update("A1:I1", [LEADER_SHEET_HEADERS], value_input_option="RAW")
        return ws
    except Exception:
        ws = spreadsheet.add_worksheet(title=LEADER_SHEET_NAME, rows=200, cols=len(LEADER_SHEET_HEADERS))
        ws.update("A1:I1", [LEADER_SHEET_HEADERS], value_input_option="RAW")
        return ws


def is_leader_account_active(username: str, secrets_obj=None, spreadsheet=None) -> bool:
    clean_user = _norm_leader_key(username)
    if not clean_user:
        return False
    sheet_records = _read_leader_sheet_rows(spreadsheet)
    for rec in sheet_records:
        if _norm_leader_key(rec["username"]) == clean_user:
            return rec["status"] == "Hoạt động"
    if secrets_obj is None:
        try:
            import streamlit as st
            src = st.secrets
        except Exception:
            src = {}
    else:
        src = secrets_obj
    entry = (src.get("leader_accounts", {}) or {}).get(clean_user)
    return isinstance(entry, dict) and bool(entry.get("active", True))


def authenticate_leader_account(username: str, password: str, secrets_obj=None, spreadsheet=None):
    clean_user = _norm_leader_key(username)
    if not clean_user or not password:
        return None

    # 1. Check sheet-backed TAI_KHOAN_LANH_DAO first
    sheet_records = _read_leader_sheet_rows(spreadsheet)
    for rec in sheet_records:
        if _norm_leader_key(rec["username"]) == clean_user:
            if rec["status"] != "Hoạt động" or not rec["salt"] or not rec["hash"]:
                return None
            actual = _pbkdf2_hex(password, rec["salt"])
            if not hmac.compare_digest(actual, rec["hash"]):
                return None
            return {
                "username": rec["username"],
                "display_name": rec["display_name"] or rec["username"],
                "role": "LANH_DAO",
                "projects": _parse_projects_field(rec["projects_raw"]),
                "read_only": True,
                "source": "sheet",
            }

    # 2. Fallback to Streamlit Secrets [leader_accounts]
    if secrets_obj is None:
        try:
            import streamlit as st
            src = st.secrets
        except Exception:
            src = {}
    else:
        src = secrets_obj
    accounts = src.get("leader_accounts", {})
    if not isinstance(accounts, dict):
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
    return {
        "username": clean_user,
        "role": "LANH_DAO",
        "projects": _parse_projects_field(entry.get("projects", ["*"])),
        "read_only": True,
        "source": "secrets",
    }


def render_leader_accounts_admin(spreadsheet, project_rows: list, current_admin: str, now_fn, audit_fn=None):
    import os
    import streamlit as st

    with st.expander("🏛️ CẤP & QUẢN LÝ TÀI KHOẢN LÃNH ĐẠO (XEM BÁO CÁO)", expanded=False):
        st.caption(
            "Tài khoản LÃNH ĐẠO tạo tại đây được lưu trong tab `TAI_KHOAN_LANH_DAO` "
            "(chỉ lưu mã băm PBKDF2-SHA256, không lưu mật khẩu gốc). Quyền chỉ xem báo cáo theo dự án được cấp."
        )

        records = _read_leader_sheet_rows(spreadsheet)
        if records:
            preview_rows = [
                {
                    "Tên đăng nhập": r["username"],
                    "Họ tên / Chức danh": r["display_name"] or "-",
                    "Dự án được xem": "Tất cả (*)" if r["projects_raw"] == "*" else r["projects_raw"],
                    "Trạng thái": r["status"],
                    "Cập nhật lúc": r["updated_at"],
                }
                for r in records
            ]
            st.dataframe(preview_rows, hide_index=True, use_container_width=True)
        else:
            st.info("Chưa có tài khoản LÃNH ĐẠO nào trong `TAI_KHOAN_LANH_DAO`.")

        project_options = []
        project_labels = {}
        for p in (project_rows or []):
            pid = str(p.get("Mã dự án", "")).strip()
            pname = str(p.get("Tên dự án", "")).strip()
            if pid and pid not in project_labels:
                project_options.append(pid)
                project_labels[pid] = f"{pid} — {pname}" if pname else pid

        with st.form("leader_account_provision_form", clear_on_submit=True):
            st.markdown("**➕ Cấp mới hoặc đặt lại mật khẩu tài khoản LÃNH ĐẠO**")
            raw_username = st.text_input(
                "Tên đăng nhập / Họ tên Lãnh đạo * (giữ nguyên đúng tên đăng ký)",
                placeholder="vd: Nguyễn Văn Thắng",
                max_chars=48,
            )
            display_name = st.text_input(
                "Họ tên / Chức danh (tùy chọn)",
                placeholder="vd: Phó Giám đốc Nguyễn Văn A",
                max_chars=80,
            )
            all_projects = st.checkbox("Xem TẤT CẢ dự án (*)", value=False)
            selected_projects = st.multiselect(
                "Hoặc chọn từng dự án được phép xem",
                options=project_options,
                format_func=lambda pid: project_labels.get(pid, pid),
            )
            pw1 = st.text_input("Mật khẩu * (tối thiểu 6 ký tự)", type="password", max_chars=128)
            pw2 = st.text_input("Nhập lại mật khẩu *", type="password", max_chars=128)
            save_btn = st.form_submit_button("💾 LƯU TÀI KHOẢN LÃNH ĐẠO", type="primary", use_container_width=True)

        if save_btn:
            clean_user = unicodedata.normalize("NFC", " ".join(str(raw_username or "").split()))
            if not clean_user or len(clean_user) < 2:
                st.error("Vui lòng nhập Tên đăng nhập / Họ tên Lãnh đạo (tối thiểu 2 ký tự).")
            elif not all_projects and not selected_projects:
                st.error("Vui lòng tick 'Xem TẤT CẢ dự án' hoặc chọn ít nhất 1 dự án.")
            elif len(pw1 or "") < 6:
                st.error("Mật khẩu cần tối thiểu 6 ký tự.")
            elif pw1 != pw2:
                st.error("Hai lần nhập mật khẩu chưa khớp.")
            else:
                try:
                    ws = _ensure_leader_sheet(spreadsheet)
                    live_records = _read_leader_sheet_rows(spreadsheet)
                    existing = next((r for r in live_records if _norm_leader_key(r["username"]) == _norm_leader_key(clean_user)), None)
                    salt = os.urandom(16).hex()
                    digest = _pbkdf2_hex(pw1, salt)
                    projects_str = "*" if all_projects else ", ".join(selected_projects)
                    when = str(now_fn())
                    row_values = [
                        clean_user,
                        str(display_name or "").strip(),
                        projects_str,
                        "Hoạt động",
                        salt,
                        digest,
                        when,
                        str(current_admin),
                        "Đặt lại mật khẩu/phạm vi" if existing else "Cấp mới trên app",
                    ]
                    if existing:
                        r_num = existing["_row"]
                        ws.update(f"A{r_num}:I{r_num}", [row_values], value_input_option="RAW")
                        action_label = "Đặt lại tài khoản"
                    else:
                        ws.append_row(row_values, value_input_option="RAW")
                        action_label = "Cấp mới tài khoản"
                    _clear_leader_cache()
                    if audit_fn:
                        audit_fn(current_admin, "QUẢN LÝ TÀI KHOẢN LÃNH ĐẠO", LEADER_SHEET_NAME, clean_user, "OK", f"{action_label}: {projects_str}")
                    st.success(f"Đã {action_label.lower()} **{clean_user}** (Phạm vi: `{projects_str}`).")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Không lưu được tài khoản LÃNH ĐẠO: {type(exc).__name__}: {exc}")

        if records:
            st.markdown("**🔒 Khóa / Mở khóa nhanh tài khoản LÃNH ĐẠO**")
            col1, col2 = st.columns([2, 1])
            with col1:
                target_user = st.selectbox(
                    "Chọn tài khoản",
                    options=[r["username"] for r in records],
                    format_func=lambda u: next(
                        (f"{r['username']} ({r['status']} • {r['projects_raw']})" for r in records if r["username"] == u),
                        u,
                    ),
                    key="leader_toggle_select",
                )
            target_rec = next((r for r in records if r["username"] == target_user), None)
            if target_rec:
                is_active = target_rec["status"] == "Hoạt động"
                next_status = "Tạm khóa" if is_active else "Hoạt động"
                btn_label = "🔒 Tạm khóa" if is_active else "🔓 Mở khóa"
                with col2:
                    st.write("")
                    st.write("")
                    if st.button(btn_label, key="leader_toggle_btn", use_container_width=True):
                        try:
                            ws = _ensure_leader_sheet(spreadsheet)
                            r_num = target_rec["_row"]
                            when = str(now_fn())
                            ws.update(
                                f"D{r_num}",
                                [[next_status]],
                                value_input_option="RAW",
                            )
                            ws.update(
                                f"G{r_num}:I{r_num}",
                                [[when, str(current_admin), f"Đổi trạng thái -> {next_status}"]],
                                value_input_option="RAW",
                            )
                            _clear_leader_cache()
                            if audit_fn:
                                audit_fn(current_admin, "KHÓA/MỞ TÀI KHOẢN LÃNH ĐẠO", LEADER_SHEET_NAME, target_user, "OK", next_status)
                            st.success(f"Đã chuyển **{target_user}** sang trạng thái `{next_status}`.")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Không cập nhật được trạng thái: {type(exc).__name__}: {exc}")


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
