"""Replay the DA880 assignment workflow using only synthetic rows and in-memory writes."""
import unittest
from copy import deepcopy
from preview_approval_ui import approval_requests, registered_site_defaults, reviewed_site_assignment
from preview_registration import role_for_specialty, team_id_from_registration
from preview_assignment import compact_site_assignment_requests
from preview_site_rights import right_updates_for_approval, owner_index, allocation_owners, RIGHT_FIELDS
from preview_signup_credentials import registration_requests, pending_row, approval_credential_requests
from preview_credential_accounts import create_hash, team_accounts
from preview_team_access import project_login_choices, resolve_login_username
from preview_team_reassignment import team_change_plan, team_change_requests
from preview_team_detach import approval_link_request
from v2_checked_append import checked_append, SCHEMAS

P="DA-TEST"
REG=SCHEMAS["DANG_KY_THANH_VIEN"]
TEAM=SCHEMAS["QUAN_LY_DOI"]
ACC=SCHEMAS["TAI_KHOAN_DOI"]
TASK=("Mã nhiệm vụ","Mã phân bổ","Mã dự án","Mã điểm","SKU","SL","Mã đội","Trạng thái")
IDS={name:i+1 for i,name in enumerate(("DANG_KY_THANH_VIEN","QUAN_LY_DOI","TAI_KHOAN_DOI","MAT_KHAU_DANG_KY","LIEN_KET_DANG_KY_DOI","VAN_CHUYEN","LAP_DAT","NHAT_KY_HE_THONG"))}
PENDING=("Mã đăng ký","Mã dự án","Salt hex","Mã băm PBKDF2","Trạng thái","Thời gian đăng ký","Ghi chú")
LINK=("Mã đăng ký","Mã đội","Mã dự án","Trạng thái liên kết","Thời gian gắn","Thời gian gỡ")
def schema(tab):
    if tab=="DANG_KY_THANH_VIEN":return REG
    if tab=="QUAN_LY_DOI":return TEAM
    if tab=="TAI_KHOAN_DOI":return ACC
    if tab=="MAT_KHAU_DANG_KY":return PENDING
    if tab=="LIEN_KET_DANG_KY_DOI":return LINK
    if tab=="VAN_CHUYEN":return ("Mã nhiệm vụ VC",*TASK[1:5],"SL giao","Mã đội VC","Trạng thái")
    if tab=="LAP_DAT":return ("Mã nhiệm vụ LD",*TASK[1:5],"SL lắp","Mã đội KTV","Trạng thái")
    return ("Thời gian","Tài khoản","Vai trò","Hành động","Đối tượng","Mã đối tượng","Kết quả","Chi tiết")
def val(cell):
    return next(iter(cell.get("userEnteredValue",{}).values()),"")
class FakeSheet:
    def __init__(self,db,tab):self.db=db;self.tab=tab
    def row_values(self,n):return list(schema(self.tab))
    def append_rows(self,rows,**kwargs):
        assert kwargs["table_range"]=="A1:O"
        start=len(self.db[self.tab])+2
        self.db[self.tab].extend(deepcopy(rows))
        return {"updates":{"updatedRange":f"{self.tab}!A{start}:O{start+len(rows)-1}","updatedRows":len(rows)}}
    def get(self,address,**kwargs):
        return [self.db[self.tab][-1]]

class Replay(unittest.TestCase):
    def setUp(self):
        self.db={t:[] for t in IDS}
        self.points=[{"Mã điểm":f"P{i:03}","Mã dự án":P,"Trạng thái":"Hoạt động","Tên xã/phường/đơn vị":f"Đơn vị thử {i}"} for i in range(1,137)]
        for i,pt in enumerate(self.points,1):
            for sku,q in [("SW",1),("LAN",305),("RJ",16 if i<=121 else 20)]:
                aid=f"PB-{i}-{sku}"
                for tab,prefix,status in [("VAN_CHUYEN","VC","Chưa giao"),("LAP_DAT","LD","Chưa lắp")]:
                    self.db[tab].append([prefix+"-"+aid,aid,P,pt["Mã điểm"],sku,q,"",status])
    def rows(self,tab):
        h=schema(tab)
        return [dict(zip(h,r+[""]*(len(h)-len(r))),_row=i+2) for i,r in enumerate(self.db[tab])]
    def apply(self,requests):
        t=deepcopy(self.db);rev={v:k for k,v in IDS.items()}
        for req in requests:
            kind,r=next(iter(req.items()))
            if kind=="appendCells":t[rev[r["sheetId"]]].extend([[val(c) for c in row["values"]] for row in r["rows"]]);continue
            if kind=="repeatCell" and "userEnteredValue" not in r["cell"]:continue
            g=r["range"];tab=rev[g["sheetId"]]
            for i in range(g["startRowIndex"],g["endRowIndex"]):
                row=t[tab][i-1]
                for j in range(g["startColumnIndex"],g["endColumnIndex"]):
                    while len(row)<=j:row.append("")
                    row[j]=val(r["cell"]) if kind=="repeatCell" else val(r["rows"][i-g["startRowIndex"]]["values"][j-g["startColumnIndex"]])
        self.db=t
    def tasks(self):return {t:self.rows(t) for t in ("VAN_CHUYEN","LAP_DAT")}
    def signup(self,rid,role,sites,public=False):
        row=[rid,46356.75,"Đội thử "+rid,"0900000001",", ".join(sites),role,"Xe tải","Chờ duyệt","","","",P,"Tự đăng ký" if public else "ADMIN:test"]
        if public:self.apply(registration_requests(IDS["DANG_KY_THANH_VIEN"],IDS["MAT_KHAU_DANG_KY"],row,pending_row(rid,P,"SyntheticOnly42","now")))
        else:checked_append(FakeSheet(self.db,"DANG_KY_THANH_VIEN"),"DANG_KY_THANH_VIEN",[row])
    def approve(self,rid,sites,public=False):
        reg=next(r for r in self.rows("DANG_KY_THANH_VIEN") if r["Mã đăng ký"]==rid)
        kind=role_for_specialty(reg["Chuyên môn"])
        tid=team_id_from_registration(rid,kind)
        plan=reviewed_site_assignment(P,kind,tid,sites,self.points,self.rows("DANG_KY_THANH_VIEN"),self.rows("QUAN_LY_DOI"),self.tasks(),[])
        team=[tid,reg["Họ tên"],reg["Số điện thoại"],kind,"","Hoạt động",P,"test"]
        cred=[]
        if public:
            pending=self.rows("MAT_KHAU_DANG_KY")[-1]
            account=["tdv_"+rid,tid,P,"DOI_TRUONG",pending["Salt hex"],pending["Mã băm PBKDF2"],"Hoạt động","now","test",""]
            cred=approval_credential_requests(IDS["MAT_KHAU_DANG_KY"],IDS["TAI_KHOAN_DOI"],pending,account)
        req=approval_requests(IDS["DANG_KY_THANH_VIEN"],IDS["QUAN_LY_DOI"],reg["_row"],"Đã duyệt",team,tid,"test",46356.75,credential_changes=cred,link_request=approval_link_request(IDS["LIEN_KET_DANG_KY_DOI"],rid,tid,P,"now"),approved_rights=right_updates_for_approval(reg["_row"],kind,sites))
        req.extend(compact_site_assignment_requests(IDS,plan,tid))
        self.apply(req);return tid
    def test_admin_signup_pending_then_approve_121_sites(self):
        sites=[x["Mã điểm"] for x in self.points[:121]]
        self.signup("DK-VC","Vận chuyển / Giao nhận",sites)
        self.assertEqual(len(self.rows("QUAN_LY_DOI")),0)
        self.assertEqual(self.rows("DANG_KY_THANH_VIEN")[0]["Trạng thái duyệt"],"Chờ duyệt")
        self.assertEqual(team_accounts({},[],[]),{})
        tid=self.approve("DK-VC",sites)
        self.assertEqual(sum(r["Mã đội VC"]==tid for r in self.rows("VAN_CHUYEN")),363)
        self.assertEqual(sum(bool(r["Mã đội KTV"]) for r in self.rows("LAP_DAT")),0)
        self.assertEqual(len(allocation_owners(self.rows("DANG_KY_THANH_VIEN"),self.rows("QUAN_LY_DOI"),P)),121)
        self.assertEqual(team_accounts({},[],self.rows("QUAN_LY_DOI")),{})
        salt,digest=create_hash("SyntheticOnly42")
        self.db["TAI_KHOAN_DOI"].append(["tdv_manual",tid,P,"DOI_TRUONG",salt,digest,"Hoạt động","now","test",""])
        accounts=team_accounts({},self.rows("TAI_KHOAN_DOI"),self.rows("QUAN_LY_DOI"))
        self.assertEqual(resolve_login_username("Đội thử DK-VC",accounts,self.rows("QUAN_LY_DOI"),P),("tdv_manual","ok"))
    def test_public_ktv_and_vc_same_site(self):
        self.signup("DK-V","Vận chuyển / Giao nhận",["P001"]);vc=self.approve("DK-V",["P001"])
        self.signup("DK-K","KTV lắp đặt",["P001"],True)
        self.assertFalse(self.rows("TAI_KHOAN_DOI"))
        ktv=self.approve("DK-K",["P001"],True)
        self.assertEqual(sum(r["Mã đội VC"]==vc for r in self.rows("VAN_CHUYEN")),3)
        self.assertEqual(sum(r["Mã đội KTV"]==ktv for r in self.rows("LAP_DAT")),3)
        self.assertEqual(self.rows("MAT_KHAU_DANG_KY")[0]["Mã băm PBKDF2"],"")
        accounts=team_accounts({},self.rows("TAI_KHOAN_DOI"),self.rows("QUAN_LY_DOI"))
        self.assertEqual(project_login_choices(self.rows("QUAN_LY_DOI"),P,accounts),["Đội thử DK-K"])
    def test_combined_remaining_15_sites(self):
        sites=[x["Mã điểm"] for x in self.points[121:]]
        self.signup("DK-B","Vận chuyển & Lắp đặt",sites)
        tid=self.approve("DK-B",sites)
        self.assertEqual(sum(r["Mã đội VC"]==tid for r in self.rows("VAN_CHUYEN")),45)
        self.assertEqual(sum(r["Mã đội KTV"]==tid for r in self.rows("LAP_DAT")),45)
    def test_duplicate_and_wrong_project_rejected(self):
        self.signup("DK-A","Vận chuyển / Giao nhận",["P001"]);self.approve("DK-A",["P001"])
        self.signup("DK-B","Vận chuyển / Giao nhận",["P001"]);before=deepcopy(self.db)
        for sites in (["P001"],["OTHER"]):
            with self.assertRaises(ValueError):self.approve("DK-B",sites)
            self.assertEqual(self.db,before)
    def test_transfer_three_skus_preserves_quantities_and_ktv(self):
        for rid,role,site in [("DK-V1","Vận chuyển / Giao nhận","P001"),("DK-V2","Vận chuyển / Giao nhận","P002"),("DK-K","KTV lắp đặt","P001")]:
            self.signup(rid,role,[site]);self.approve(rid,[site])
        teams=self.rows("QUAN_LY_DOI");regs=self.rows("DANG_KY_THANH_VIEN")
        original_ld=deepcopy(self.db["LAP_DAT"]);qty=[r[:6] for r in self.db["VAN_CHUYEN"]]
        plan=team_change_plan(teams[0],["P001"],"VC",self.tasks(),[],target_team=teams[1],registrations=regs,all_teams=teams)
        self.assertEqual(len(plan["changes"]),3)
        self.apply(team_change_requests(plan,IDS,"now","test"))
        self.assertEqual(self.db["LAP_DAT"],original_ld)
        self.assertEqual([r[:6] for r in self.db["VAN_CHUYEN"]],qty)
        self.assertEqual(sum(r["Mã đội VC"]==teams[1]["Mã đội"] for r in self.rows("VAN_CHUYEN")),6)
    def test_proof_blocks_transfer(self):
        self.signup("DK-V","Vận chuyển / Giao nhận",["P001"]);self.approve("DK-V",["P001"])
        self.db["VAN_CHUYEN"][0][7]="Đã giao một phần";before=deepcopy(self.db)
        with self.assertRaises(ValueError):team_change_plan(self.rows("QUAN_LY_DOI")[0],["P001"],"VC",self.tasks(),[],registrations=self.rows("DANG_KY_THANH_VIEN"),all_teams=self.rows("QUAN_LY_DOI"))
        self.assertEqual(self.db,before)
    def test_embedded_comma_name_resolves(self):
        points=[{"Mã điểm":"P","Tên xã/phường/đơn vị":"Báo, phát thanh và truyền hình tỉnh"}]
        selected,unknown=registered_site_defaults("Báo, phát thanh và truyền hình tỉnh",points)
        self.assertEqual(selected,["P"])
        self.assertEqual(unknown,[])
    def test_document_unsupported_role_options(self):
        self.assertEqual(role_for_specialty("Điều phối / Giám sát"),"")
        self.assertEqual(role_for_specialty("Kho vận / Hậu cứ"),"")
