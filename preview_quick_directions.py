"""Read-only, local-browser route finder. No GPS is written to Sheets."""
import json
import math
from pathlib import Path

def coordinates(lat, lon):
    try:
        a,b=float(str(lat).strip()),float(str(lon).strip())
    except (TypeError, ValueError):
        return None
    if not math.isfinite(a) or not math.isfinite(b) or not (-90<=a<=90 and -180<=b<=180):
        return None
    return ",".join(f"{v:.8f}".rstrip("0").rstrip(".") or "0" for v in (a,b))

def navigation_points(rows, project=None, assigned=()):
    """Search only active sites; prioritize assigned points without giving reporting rights."""
    result=[]
    seen=set()
    assigned=set(assigned)
    for row in rows:
        pid=str(row.get("Mã điểm") or "").strip()
        proj=str(row.get("Mã dự án") or "").strip()
        name=str(row.get("Tên xã/phường/đơn vị") or "").strip()
        if not pid or not name or not proj or (project is not None and proj!=project):
            continue
        if row.get("Trạng thái")!="Hoạt động" or (proj,pid) in seen:
            continue
        seen.add((proj,pid))
        pin=coordinates(row.get("Vĩ độ"),row.get("Kinh độ"))
        addr=str(row.get("Địa chỉ chi tiết") or "").strip()
        province=str(row.get("Tỉnh/Thành") or "").strip()
        destination=pin or ", ".join(x for x in (name,addr,province,"Việt Nam") if x)
        result.append({"id":pid,"project":proj,"name":name,"address":", ".join(x for x in (addr,province) if x),
                       "destination":destination,"verified_pin":bool(pin),"assigned":(proj,pid) in assigned})
    return sorted(result,key=lambda r:(not r["assigned"],r["name"].casefold(),r["project"],r["id"]))

def navigation_html(points):
    template=(Path(__file__).resolve().parent/"preview_quick_directions.html").read_text(encoding="utf-8")
    # JSON data is never treated as markup, including a hostile closing script tag.
    payload=json.dumps(points,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return template.replace("__POINTS_JSON__",payload,1)
