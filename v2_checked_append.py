"""Strict table schema and explicit append ranges for legacy V2 integration.
No direct Google imports: testable with a fake worksheet.
"""
import re
import math

SCHEMAS = {
    "DANH_SACH_DU_AN": ("Mã dự án","Tên dự án","Ngày bắt đầu","Hạn hoàn thành","Trạng thái","Admin phụ trách","Ghi chú"),
    "DANH_SACH_DIEM": ("Mã điểm","Mã dự án","Tên xã/phường/đơn vị","Địa chỉ chi tiết","Tỉnh/Thành","Khu vực/Tuyến","Vĩ độ","Kinh độ","Link Google Maps","Trạng thái","Ghi chú"),
    "NHAP_KHO": ("Mã phiếu nhập","Mã dự án","Ngày nhập","SKU","Tên hàng hóa","Đơn vị tính","SL thực nhận","Đơn vị giao","Người nhập","Ghi chú"),
    "NHAT_KY_HE_THONG": ("Thời gian","Tài khoản","Vai trò","Hành động","Đối tượng","Mã đối tượng","Kết quả","Chi tiết"),
    "DANG_KY_THANH_VIEN": ("Mã đăng ký","Thời gian","Họ tên","Số điện thoại","Địa bàn đề xuất","Chuyên môn","Phương tiện","Trạng thái duyệt","Mã đội được gán","Người duyệt","Thời gian duyệt","Mã dự án đăng ký","Người nhập hồ sơ","Điểm VC Admin duyệt","Điểm LĐ Admin duyệt"),
    "TAI_KHOAN_DOI": ("Mã tài khoản","Mã đội","Mã dự án","Vai trò","Salt hex","Mã băm PBKDF2","Trạng thái","Cập nhật lúc","ADMIN cấp","Ghi chú"),
    "QUAN_LY_DOI": ("Mã đội","Tên đội/đội trưởng","SĐT đội trưởng","Loại nhiệm vụ","Mã tài khoản","Trạng thái","Mã dự án","Ghi chú"),
    "TIEN_DO": ("Mã dự án","Mã điểm","Tên điểm","Số nhiệm vụ VC","VC đã giao","Số nhiệm vụ LD","LD đã lắp","Trạng thái điểm","Cập nhật lúc"),
    "BAN_GIAO_TAP_KET": ("Mã dòng","Mã biên bản hệ thống","Mã dự án","Mã đội KTV nhận","Tên đội KTV nhận","Khu vực theo hợp đồng","Điểm tập kết","Địa chỉ tập kết","Mã điểm","Tên địa điểm","SKU","SL định mức điểm","SL KTV thực nhận","ĐVT","Tên đội VC giao","Số biên bản giấy","Link ảnh biên bản ký","Thời điểm ghi nhận","Trạng thái","Ghi chú","Mã đội VC giao"),
}
class AppendUnconfirmed(RuntimeError):
    """Write may have happened; never retry blindly."""

def normalized(value):return " ".join(str(value or "").split())
def column(n):
    if n<1:raise ValueError("Invalid width")
    result=""
    while n:
        n,r=divmod(n-1,26);result=chr(65+r)+result
    return result

def checked_append(ws,name,rows):
    headers=SCHEMAS.get(name)
    if not headers:raise ValueError("Bảng chưa có schema được duyệt: "+name)
    width=len(headers);end=column(width)
    actual=ws.row_values(1)
    if tuple(map(normalized,actual))!=headers:
        raise ValueError("Cấu trúc tiêu đề không khớp: "+name)
    payload=[]
    for source in rows:
        row=list(source)
        if len(row)>width or (len(row)!=width and not (name=="DANG_KY_THANH_VIEN" and len(row)==13)):
            raise ValueError("Số trường không khớp: "+name)
        row=[x if x is not None else "" for x in row]+[""]*(width-len(row))
        if not str(row[0]).strip():raise ValueError("Thiếu khóa dòng.")
        payload.append(row)
    if not payload:raise ValueError("Không có dữ liệu ghi.")
    # RAW retains numeric date serials, identifiers and literal text.
    # Use A1:<last schema column> so unrelated cells cannot choose the write table.
    try:
        result=ws.append_rows(payload,value_input_option="RAW",table_range=f"A1:{end}",insert_data_option="INSERT_ROWS",include_values_in_response=True)
        update=result.get("updates",{})
        address=update.get("updatedRange","").split("!")[-1].replace("$","")
        match=re.fullmatch(r"A(\d+):([A-Z]+)(\d+)",address)
        if not match or match.group(2)!=end or int(match.group(1))<2 or int(match.group(3))-int(match.group(1))+1!=len(payload) or update.get("updatedRows")!=len(payload):
            raise AppendUnconfirmed("Vị trí ghi chưa được xác nhận; không ghi lại.")
        actual_rows=ws.get(address,value_render_option="UNFORMATTED_VALUE")
        def clean(row):
            return list(row)+[""]*(width-len(row))
        def same(expected,actual):
            if isinstance(expected,(int,float)) and not isinstance(expected,bool):
                return isinstance(actual,(int,float)) and not isinstance(actual,bool) and math.isclose(expected,actual,rel_tol=1e-12,abs_tol=1e-10)
            return str(expected if expected is not None else "")==str(actual if actual is not None else "")
        if len(actual_rows)!=len(payload) or any(len(a)>width or any(not same(e,v) for e,v in zip(clean(b),clean(a))) for b,a in zip(payload,actual_rows)):
            raise AppendUnconfirmed("Đọc lại không khớp; đối soát trước khi ghi lại.")
        return address
    except AppendUnconfirmed:raise
    except Exception as exc:raise AppendUnconfirmed("Chưa xác nhận kết quả ghi; không ghi lại trước khi đối soát.") from exc
