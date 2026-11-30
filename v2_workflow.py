"""V2 isolated workflow. No external I/O, no production data or credentials.

Explicit per-site tender quantities are independent of stock receipts.
All changes use a copy; a validation error leaves the original state intact.
"""
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from uuid import uuid4
from collections import defaultdict
import unicodedata

def norm(s):
    return " ".join(unicodedata.normalize("NFKC", str(s or "")).casefold().replace(",", " ").split())

def positive(value, integer=False, zero=False):
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Số lượng không hợp lệ.") from None
    if not d.is_finite() or d < 0 or (not zero and d == 0) or (integer and d != d.to_integral_value()) or d.as_tuple().exponent < -3:
        raise ValueError("Số lượng không hợp lệ hoặc sai đơn vị.")
    return d

def initial():
    return dict(project="", sites={}, items={}, receipts=[], allocations={}, teams={}, assignments={}, handovers={}, reports={}, audit=[])

def record(s, action, detail):
    s["audit"].append(dict(action=action, detail=detail))

def project(s, code):
    code=str(code).strip()
    if not code or s["project"]:
        raise ValueError("Mã dự án rỗng hoặc đã có dự án.")
    t=deepcopy(s);t["project"]=code;record(t,"Tạo dự án",code);return t

def add_sites(s, rows):
    if not s["project"]:
        raise ValueError("Cần tạo dự án trước.")
    t=deepcopy(s);names={norm(r["name"]) for r in t["sites"].values()}
    for code,name,pc in rows:
        code,name=str(code).strip(),str(name).strip()
        if not code or not name or code in t["sites"] or norm(name) in names:
            raise ValueError("Mã hoặc tên điểm thiếu/trùng: "+name)
        q=positive(pc,integer=True)
        if q>23:
            raise ValueError("Điểm vượt 23 PC: cần duyệt cấu hình Switch riêng.")
        t["sites"][code]=dict(name=name,pc=int(q),quota={});names.add(norm(name))
    if not rows:
        raise ValueError("Chưa có danh sách điểm.")
    record(t,"Nạp địa điểm",str(len(rows)));return t

def catalog(s, sku, name, unit, stage, integer, kind="OTHER"):
    sku,name,unit=map(lambda x:str(x).strip(),(sku,name,unit))
    if not s["project"] or not all((sku,name,unit)) or stage not in ("GD1","GD2"):
        raise ValueError("Thông tin danh mục chưa hợp lệ.")
    kinds={"GD1":{"SWITCH","CABLE","RJ45","OTHER"},"GD2":{"PC","OTHER"}}
    if kind not in kinds[stage]:
        raise ValueError("Nhóm vật tư không đúng giai đoạn.")
    if any(k[1]==stage for k in s["handovers"]):
        raise ValueError("Đã có bàn giao giai đoạn này; thay đổi danh mục cần đối soát.")
    if sku in s["items"] or any(norm(k)==norm(sku) for k in s["items"]):
        raise ValueError("SKU đã tồn tại; chọn SKU cũ để nhập bổ sung.")
    t=deepcopy(s);t["items"][sku]=dict(name=name,unit=unit,stage=stage,integer=bool(integer),kind=kind)
    record(t,"Tạo SKU",sku);return t

def set_quota(s, sku, mapping):
    if sku not in s["items"] or not mapping:
        raise ValueError("Chưa chọn SKU hoặc điểm.")
    t=deepcopy(s)
    for pid,value in mapping.items():
        if pid not in t["sites"]:
            raise ValueError("Điểm không thuộc dự án.")
        if done(t,pid,t["items"][sku]["stage"]):
            raise ValueError("Giai đoạn đã bàn giao; không đổi định mức.")
        if (pid,sku) in t["allocations"]:
            raise ValueError("Đã phân bổ SKU tại điểm; thu hồi trước khi đổi định mức.")
        t["sites"][pid]["quota"][sku]=positive(value,t["items"][sku]["integer"],zero=True)
    record(t,"Duyệt định mức",f"{sku}: {len(mapping)} điểm");return t

def receive(s, sku, amount, rid):
    if sku not in s["items"] or not rid or any(r["id"]==rid for r in s["receipts"]):
        raise ValueError("SKU không có hoặc mã phiếu đã tồn tại.")
    q=positive(amount,s["items"][sku]["integer"])
    t=deepcopy(s);t["receipts"].append(dict(id=rid,sku=sku,qty=q))
    record(t,"Nhập kho",f"{rid}: {sku} x {q:g}");return t

def inventory(s):
    result={sku:dict(received=Decimal(0),allocated=Decimal(0),remaining=Decimal(0)) for sku in s["items"]}
    for r in s["receipts"]:result[r["sku"]]["received"]+=r["qty"]
    for (_,sku),r in s["allocations"].items():result[sku]["allocated"]+=r["qty"]
    for r in result.values():r["remaining"]=r["received"]-r["allocated"]
    return result

def preview(s, points, skus):
    if not points or not skus or len(set(points))!=len(points) or len(set(skus))!=len(skus):
        raise ValueError("Danh sách điểm/SKU rỗng hoặc trùng.")
    rows=[];totals=defaultdict(Decimal);stock=inventory(s)
    for pid in points:
        if pid not in s["sites"]:raise ValueError("Điểm không hợp lệ.")
        for sku in skus:
            if sku not in s["items"] or sku not in s["sites"][pid]["quota"]:
                raise ValueError(f"Chưa duyệt định mức {pid}/{sku}.")
            q=s["sites"][pid]["quota"][sku]
            if not q:continue
            if (pid,sku) in s["allocations"]:raise ValueError(f"Đã phân bổ {pid}/{sku}.")
            rows.append((pid,sku,q));totals[sku]+=q
    if not rows:raise ValueError("Không có định mức dương.")
    for sku,q in totals.items():
        if q>stock[sku]["remaining"]:raise ValueError(f"{sku}: cần {q:g}, còn {stock[sku]['remaining']:g}.")
    return rows

def allocate(s, points, skus, expected_count, approved_rows, batch):
    rows=preview(s,points,skus)
    if not batch or any(r["batch"]==batch for r in s["allocations"].values()):
        raise ValueError("Mã đợt trùng hoặc rỗng.")
    if len(set(p for p,_,_ in rows))!=expected_count or list(rows)!=list(approved_rows):
        raise ValueError("Danh sách/định mức đã thay đổi so với xác nhận.")
    t=deepcopy(s)
    for pid,sku,q in rows:
        t["allocations"][(pid,sku)]=dict(batch=batch,qty=q,delivered=Decimal(0),installed=Decimal(0),direct=Decimal(0),hub=Decimal(0))
    record(t,"Phân bổ",f"{batch}: {expected_count} điểm, {len(rows)} dòng")
    return t

def withdraw(s,batch):
    targets=[k for k,r in s["allocations"].items() if r["batch"]==batch]
    if not targets:raise ValueError("Không có đợt phân bổ.")
    if any(s["allocations"][k]["delivered"] or s["allocations"][k]["installed"] for k in targets):
        raise ValueError("Đã giao/lắp: cần đối soát, không tự thu hồi.")
    t=deepcopy(s)
    for k in targets:del t["allocations"][k]
    record(t,"Thu hồi phân bổ",batch);return t

def add_team(s, code, name, role):
    code,name=str(code).strip(),str(name).strip()
    if not code or not name or code in s["teams"] or role not in ("VC","GD1","GD2"):
        raise ValueError("Thông tin đội không hợp lệ hoặc trùng mã.")
    t=deepcopy(s);t["teams"][code]=dict(name=name,role=role)
    record(t,"Duyệt đội",code);return t

def assign_team(s,pid,role,team):
    if pid not in s["sites"] or s["teams"].get(team,{}).get("role")!=role:
        raise ValueError("Đội hoặc điểm không đúng nghiệp vụ.")
    old=s["assignments"].get((pid,role))
    if old and old!=team and any(k[0]==pid and (r["delivered"] if role=="VC" else r["installed"]) for k,r in s["allocations"].items() if role=="VC" or s["items"][k[1]]["stage"]==role):
        raise ValueError("Đã phát sinh thực tế; không tự đổi đội.")
    t=deepcopy(s);t["assignments"][(pid,role)]=team;record(t,"Phân công",f"{pid}/{role}/{team}");return t

def done(s,pid,stage):
    return bool(s["handovers"].get((pid,stage)))

def report(s,pid,role,team,sku,amount,rid,photo_count=0,gps=None,channel="DIRECT",reference="",receiver=""):
    if not rid or rid in s["reports"]:raise ValueError("Mã báo cáo trùng/rỗng.")
    if type(photo_count) is not int or not 1<=photo_count<=5:raise ValueError("Cần 1–5 ảnh minh chứng.")
    if role not in ("VC","GD1","GD2"):raise ValueError("Nghiệp vụ không hợp lệ.")
    if role!="VC":
        if not isinstance(gps,(tuple,list)) or len(gps)!=2 or not (-90<=gps[0]<=90 and -180<=gps[1]<=180):
            raise ValueError("Thiếu tọa độ GPS hợp lệ.")
    if s["assignments"].get((pid,role))!=team or not team:
        raise ValueError("Đội chưa được phân công.")
    k=(pid,sku);r=s["allocations"].get(k)
    if not r:raise ValueError("Chưa phân bổ SKU.")
    if role=="VC":
        if channel not in ("DIRECT","HUB"):raise ValueError("Hình thức giao hàng không hợp lệ.")
        if channel=="HUB" and (not str(reference).strip() or not receiver or receiver!=s["assignments"].get((pid,s["items"][sku]["stage"]))):
            raise ValueError("Tập kết cần số biên bản và đúng đội KTV nhận.")
    if role!="VC":
        if s["items"][sku]["stage"]!=role or done(s,pid,role):raise ValueError("Sai giai đoạn hoặc đã bàn giao.")
        if role=="GD2" and not done(s,pid,"GD1"):raise ValueError("GĐ1 chưa bàn giao.")
    q=positive(amount,s["items"][sku]["integer"])
    field="delivered" if role=="VC" else "installed"
    cap=r["qty"] if role=="VC" else r["delivered"]
    if r[field]+q>cap:raise ValueError("Số thực hiện vượt số được giao/phân bổ.")
    t=deepcopy(s);t["allocations"][k][field]+=q
    if role=="VC":t["allocations"][k]["hub" if channel=="HUB" else "direct"]+=q
    t["reports"][rid]=dict(point=pid,role=role,sku=sku,qty=q,team=team,photo_count=photo_count,gps=gps,channel=channel if role=="VC" else "",reference=reference,receiver=receiver)
    record(t,"Báo cáo",rid);return t

def handover(s,pid,stage,team,checked,reference,tested_count=0,uplink=False):
    if stage not in ("GD1","GD2") or not checked or not str(reference).strip() or s["assignments"].get((pid,stage))!=team or not team or done(s,pid,stage):
        raise ValueError("Thiếu kiểm tra/biên bản, sai quyền hoặc đã bàn giao.")
    if stage=="GD2" and not done(s,pid,"GD1"):raise ValueError("GĐ1 chưa bàn giao.")
    planned=[sku for sku,it in s["items"].items() if it["stage"]==stage]
    quotas=s["sites"][pid]["quota"]
    if not planned or any(sku not in quotas for sku in planned):raise ValueError("Định mức giai đoạn chưa đầy đủ.")
    required=[sku for sku in planned if quotas[sku]>0]
    by_kind=defaultdict(Decimal)
    for sku in required:by_kind[s["items"][sku]["kind"]]+=quotas[sku]
    pc=s["sites"][pid]["pc"]
    if type(tested_count) is not int or tested_count!=pc:
        raise ValueError("Số điểm mạng/PC kiểm tra phải đúng số PC kế hoạch.")
    if stage=="GD1" and (not uplink or by_kind["SWITCH"]!=1 or by_kind["CABLE"]<=0 or by_kind["RJ45"]<2*pc):
        raise ValueError("GĐ1 cần đủ 1 Switch, cáp, tối thiểu 2 jack/PC và kiểm tra kết nối.")
    if stage=="GD2" and by_kind["PC"]!=pc:
        raise ValueError("Định mức PC chưa khớp số PC kế hoạch.")
    if not required or any(s["allocations"].get((pid,sku),{}).get("installed")!=quotas[sku] for sku in required):
        raise ValueError("Chưa thực hiện đủ định mức đã duyệt.")
    t=deepcopy(s);t["handovers"][(pid,stage)]=dict(reference=str(reference).strip(),tested_count=tested_count,uplink=bool(uplink));record(t,"Bàn giao",f"{pid}/{stage}");return t

def adjust(s,pid,sku,expected,new_amount):
    key=(pid,sku);old=s["allocations"].get(key)
    if not old or old["qty"]!=positive(expected) or old["delivered"] or old["installed"] or done(s,pid,s["items"][sku]["stage"]):
        raise ValueError("Không được điều chỉnh: sai số cũ hoặc đã thực hiện.")
    q=positive(new_amount,s["items"][sku]["integer"])
    if q-old["qty"]>inventory(s)[sku]["remaining"]:raise ValueError("Vượt tồn kho.")
    t=deepcopy(s);t["allocations"][key]["qty"]=q;t["sites"][pid]["quota"][sku]=q
    record(t,"Điều chỉnh định mức và phân bổ",f"{pid}/{sku}: {old['qty']:g} -> {q:g}");return t
