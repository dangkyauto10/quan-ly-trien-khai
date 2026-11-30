"""Revoke an untouched allocation batch in the original app, preserving receipts and project."""
from collections import Counter
from preview_allocation_adjust import allocation_batch_code, _quantity_value, _unique, _unstarted, _position
from preview_progress_rules import site_progress

TABLES=("DM_CHUAN","KHO_PHAN_BO","VAN_CHUYEN","LAP_DAT","TIEN_DO","NHAT_KY_HE_THONG")
def revoke_plan(project,batch,snap,ids,actor,stamp):
    if not all((project,batch,actor,stamp)) or any(t not in ids for t in TABLES):
        raise ValueError("Thiếu phạm vi thu hồi.")
    if any(t not in snap for t in (*TABLES[:5],"BAO_CAO_TRIEN_KHAI","BAN_GIAO_TAP_KET")):
        raise ValueError("Thiếu bảng đối soát.")
    al=[r for r in snap["KHO_PHAN_BO"] if r.get("Mã dự án")==project and allocation_batch_code(r)==batch]
    if not al:raise ValueError("Không tìm thấy đợt.")
    if len({r.get("Mã phân bổ") for r in al})!=len(al) or any(not r.get("Mã phân bổ") or r.get("Trạng thái")!="Đã phân bổ" for r in al):
        raise ValueError("Mã phân bổ hoặc trạng thái bất thường.")
    removed={t:set() for t in TABLES[:5]}
    affected=set()
    for r in al:
        pid,sku,aid=r.get("Mã điểm"),r.get("SKU"),r["Mã phân bổ"]
        if not pid or not sku:raise ValueError("Thiếu mã điểm hoặc SKU.")
        affected.add(pid)
        if any(x.get("Mã dự án")==project and x.get("Mã điểm")==pid for t in ("BAO_CAO_TRIEN_KHAI","BAN_GIAO_TAP_KET") for x in snap[t]):
            raise ValueError("Điểm có chứng từ/báo cáo; cần đối soát riêng.")
        dm=_unique(snap["DM_CHUAN"],lambda x:x.get("Mã dự án")==project and x.get("Mã đợt phân bổ")==batch and x.get("Mã điểm")==pid and x.get("SKU")==sku,"DM "+aid)
        vc=_unique(snap["VAN_CHUYEN"],lambda x:x.get("Mã dự án")==project and x.get("Mã phân bổ")==aid,"VC "+aid)
        ld=_unique(snap["LAP_DAT"],lambda x:x.get("Mã dự án")==project and x.get("Mã phân bổ")==aid,"LD "+aid)
        _unstarted(vc,"Chưa giao","VC "+aid)
        _unstarted(ld,"Chưa lắp","LD "+aid)
        qty=_quantity_value(r,"SL phân bổ","Kho")
        for t,x,field in (("DM_CHUAN",dm,"SL phân bổ"),("VAN_CHUYEN",vc,"SL giao"),("LAP_DAT",ld,"SL lắp")):
            if x.get("Mã điểm")!=pid or x.get("SKU")!=sku or _quantity_value(x,field,t)!=qty:raise ValueError("Bảng liên kết không khớp: "+aid)
            removed[t].add(_position(x,t))
        removed["KHO_PHAN_BO"].add(_position(r,"Kho"))
    if any(len(removed[t])!=len(al) for t in TABLES[:4]):raise ValueError("Liên kết trùng.")
    vc=[r for r in snap["VAN_CHUYEN"] if r.get("_row",0)-1 not in removed["VAN_CHUYEN"]]
    ld=[r for r in snap["LAP_DAT"] if r.get("_row",0)-1 not in removed["LAP_DAT"]]
    requests=[]
    def cell(v):return {"userEnteredValue":{"numberValue":v} if isinstance(v,int) else {"stringValue":str(v)}}
    for pid in sorted(affected):
        old=_unique(snap["TIEN_DO"],lambda x:x.get("Mã dự án")==project and x.get("Mã điểm")==pid,"Tiến độ "+pid)
        progress=site_progress(project,pid,vc,ld)
        if not progress["total_vc"] and not progress["total_ld"]:
            removed["TIEN_DO"].add(_position(old,"Tiến độ"))
        else:
            vals=[project,pid,old.get("Tên điểm",""),progress["total_vc"],progress["vc_done"],progress["total_ld"],progress["ld_done"],progress["status"],stamp]
            requests.append({"updateCells":{"start":{"sheetId":ids["TIEN_DO"],"rowIndex":_position(old,"Tiến độ"),"columnIndex":0},"rows":[{"values":[cell(v) for v in vals]}],"fields":"userEnteredValue"}})
    for tab,positions in removed.items():
        ranges=[]
        for pos in sorted(positions):
            if ranges and pos==ranges[-1][1]:ranges[-1][1]+=1
            else:ranges.append([pos,pos+1])
        for a,b in reversed(ranges):
            requests.append({"deleteDimension":{"range":{"sheetId":ids[tab],"dimension":"ROWS","startIndex":a,"endIndex":b}}})
    log=[stamp,actor,"ADMIN","THU HỒI PHÂN BỔ","KHO_PHAN_BO",batch,"OK",f"{project}: {len(al)} dòng, {len(affected)} điểm"]
    requests.append({"appendCells":{"sheetId":ids["NHAT_KY_HE_THONG"],"rows":[{"values":[cell(x) for x in log]}],"fields":"userEnteredValue"}})
    return requests,len(al),len(affected)
