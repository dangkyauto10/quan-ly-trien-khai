"""Real Streamlit report screen, isolated fake Sheets/Drive/camera/GPS.
Never connects to production. Exercise three roles and hub/direct routes.
"""
import ast
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]
SRC=(ROOT/"preview_app.py").read_text(encoding="utf-8")
REPORT=ast.get_source_segment(SRC,next(n for n in ast.parse(SRC).body if isinstance(n,ast.FunctionDef) and n.name=="report"))

HARNESS=r'''
import streamlit as real_st
import base64, io, json, uuid
from urllib.parse import quote
from types import SimpleNamespace
from copy import deepcopy
from preview_report_commit import numeric, allocated_report_item, atomic_report_requests, pending_quantity, COMBINED_MODE, combined_report_plan, atomic_combined_report_requests
from preview_handover import installer_handover, site_may_complete_installation
from preview_site_rights import approved_team_site_overview
from preview_hub import hub_plan, verify_vc_assignment, signed_receipt_lines
from decimal import Decimal
P="TEST-DA880"; POINT="P001"
HEAD={
 "DANH_SACH_DIEM":["Mã điểm","Mã dự án","Tên xã/phường/đơn vị","Địa chỉ chi tiết","Tỉnh/Thành","Trạng thái"],
 "QUAN_LY_DOI":["Mã đội","Tên đội/đội trưởng","Mã dự án","Loại nhiệm vụ","Trạng thái"],
 "DANG_KY_THANH_VIEN":["Mã đăng ký","Mã dự án đăng ký","Mã đội được gán","Trạng thái duyệt","Điểm VC Admin duyệt","Điểm LĐ Admin duyệt"],
 "VAN_CHUYEN":["Mã nhiệm vụ VC","Mã phân bổ","Mã dự án","Mã điểm","SKU","SL giao","Mã đội VC","Trạng thái","Thời gian báo cáo","Link ảnh","Link Maps","Mã báo cáo","SL thực tế","Ghi chú","Tên xã/phường/đơn vị"],
 "LAP_DAT":["Mã nhiệm vụ LD","Mã phân bổ","Mã dự án","Mã điểm","SKU","SL lắp","Mã đội KTV","Trạng thái","Thời gian báo cáo","Link ảnh","Link Maps","Mã báo cáo","SL thực tế","Ghi chú","Tên xã/phường/đơn vị"],
 "KHO_PHAN_BO":["Mã phân bổ","Mã đợt","Mã dự án","Mã điểm","SKU","Tên hàng hóa","ĐVT","SL phân bổ","Thời gian phân bổ","Trạng thái","Ghi chú"],
 "BAN_GIAO_TAP_KET":["Mã dòng","Mã biên bản hệ thống","Mã dự án","Mã đội KTV nhận","Tên đội KTV nhận","Khu vực theo hợp đồng","Điểm tập kết","Địa chỉ tập kết","Mã điểm","Tên địa điểm","SKU","SL định mức điểm","SL KTV thực nhận","ĐVT","Tên đội VC giao","Số biên bản giấy","Link ảnh biên bản ký","Thời điểm ghi nhận","Trạng thái","Ghi chú","Mã đội VC giao"],
 "BAO_CAO_TRIEN_KHAI":["Mã báo cáo","Thời gian máy chủ","Mã dự án","Mã điểm","Mã đội","Loại báo cáo","Danh sách mã nhiệm vụ","Danh sách SKU:SL thực tế","Link ảnh","Link Google Maps","GPS vĩ độ","GPS kinh độ","Kết quả đối soát","Trạng thái đồng bộ","Ghi chú"],
 "TIEN_DO":["Mã dự án","Mã điểm","Tên điểm","Số nhiệm vụ VC","VC đã giao","Số nhiệm vụ LD","LD đã lắp","Trạng thái điểm","Cập nhật lúc"],
 "NHAT_KY_HE_THONG":["Thời gian","Tài khoản","Vai trò","Hành động","Đối tượng","Mã đối tượng","Kết quả","Chi tiết"],
}
IDS={t:i+1 for i,t in enumerate(HEAD)}
REV={i:t for t,i in IDS.items()}
class ST:
    secrets={"google_drive_oauth":dict(client_id="fake",client_secret="fake",refresh_token="fake",picker_api_key="fake")}
    def __getattr__(self,k):return getattr(real_st,k)
st=ST()
PREVIEW_PHOTO_FOLDER_ID="fake"
def data_row(tab,row,i):
    return dict(zip(HEAD[tab],row+[""]*(len(HEAD[tab])-len(row))),_row=i+2)
def read_sheet(tab):
    return [data_row(tab,r,i) for i,r in enumerate(deepcopy(st.session_state.db[tab]))]
read_sheet.clear=lambda:None
read_sheet_live=read_sheet
def lookup(rows,key,value):return next((r for r in rows if r.get(key)==value),None)
def sheet(tab):return SimpleNamespace(id=IDS[tab])
def val(c):return next(iter(c.get("userEnteredValue",{}).values()),"")
def commit(payload):
    db=deepcopy(st.session_state.db)
    for req in payload["requests"]:
        if "appendCells" in req:
            q=req["appendCells"]
            db[REV[q["sheetId"]]].extend([[val(c) for c in r["values"]] for r in q["rows"]])
        else:
            q=req["updateCells"]; start=q["start"];tab=REV[start["sheetId"]]
            for di,r in enumerate(q["rows"]):
                line=db[tab][start["rowIndex"]+di-1]
                for dj,c in enumerate(r["values"]):
                    col=start["columnIndex"]+dj
                    while len(line)<=col:line.append("")
                    line[col]=val(c)
    st.session_state.db=db
def client():return [SimpleNamespace(batch_update=commit)]
def require_role(*roles):return {"role":"DOI_TRUONG","team_id":st.session_state.test_team,"username":"test"}
def display_centered_table(rows,**kwargs):st.dataframe(rows,hide_index=True)
def capture_report_photos(**kwargs):
    if not st.session_state.get("photo_ok",True):return {"photos":[]}
    return {"photos":[{"name":"synthetic.jpg","data":"data:image/jpeg;base64,YWJj"}]}
def streamlit_geolocation():
    return {"latitude":22.1,"longitude":105.2} if st.session_state.get("gps_ok",True) else None
def verify_configured_photo_folder():
    if not st.session_state.get("drive_ok",True):raise RuntimeError("simulated denied")
def drive_error_summary(exc):return str(exc)
def images_to_drive(*args):
    st.session_state.uploads+=1
    return ["https://drive.google.com/fake-test-only"]
def now():return "2026-12-01T07:30:00+07:00"
def fail(message):
    st.error(message);st.stop()
components=SimpleNamespace(html=lambda *a,**k:None)
if "db" not in st.session_state:
    db={tab:[] for tab in HEAD}
    combined=SCENARIO=="combined"
    vc="BOTH" if combined else "VC"
    ld="BOTH" if combined else "KTV"
    db["DANH_SACH_DIEM"]=[[POINT,P,"Đơn vị thử","Địa chỉ thử","Tỉnh thử","Hoạt động"]]
    if combined:
        db["QUAN_LY_DOI"]=[[vc,"Đội thử",P,"VC+KTV","Hoạt động"]]
        db["DANG_KY_THANH_VIEN"]=[["R",P,vc,"Đã duyệt",POINT,POINT]]
    else:
        db["QUAN_LY_DOI"]=[[vc,"Đội VC",P,"VC","Hoạt động"],[ld,"Đội KTV",P,"KTV","Hoạt động"]]
        db["DANG_KY_THANH_VIEN"]=[["R1",P,vc,"Đã duyệt",POINT,""],["R2",P,ld,"Đã duyệt","",POINT]]
    for sku,name,unit,q in [("SW","Switch","Chiếc",1),("LAN","Dây mạng","Mét",305),("RJ","Jack","Chiếc",16)]:
        aid="PB-"+sku
        db["KHO_PHAN_BO"].append([aid,"B",P,POINT,sku,name,unit,q,"now","Đã phân bổ",""])
        db["VAN_CHUYEN"].append(["VC-"+sku,aid,P,POINT,sku,q,vc,"Chưa giao","","","","","","","Đơn vị thử"])
        db["LAP_DAT"].append(["LD-"+sku,aid,P,POINT,sku,q,ld,"Chưa lắp","","","","","","","Đơn vị thử"])
    db["TIEN_DO"]=[[P,POINT,"Đơn vị thử",3,0,3,0,"Chưa thực hiện",""]]
    st.session_state.db=db
    st.session_state.test_team=ld if SCENARIO in ("ktv","hub") else vc
    st.session_state.uploads=0
    if SCENARIO=="hub":
        team=read_sheet("QUAN_LY_DOI")[1]
        lines,_=hub_plan(team,[POINT],read_sheet("LAP_DAT"),read_sheet("DANH_SACH_DIEM"),read_sheet("KHO_PHAN_BO"))
        verify_vc_assignment(lines,vc,read_sheet("VAN_CHUYEN"))
        db["BAN_GIAO_TAP_KET"]=signed_receipt_lines("BB",team,lines,"Khu vực thử","Kho thử","Địa chỉ thử","Đội VC","BB-TEST","https://drive.google.com/fake-bb","now",vc)
        st.session_state.db=db
'''
def app(scenario):
    return AppTest.from_string("SCENARIO="+repr(scenario)+"\n"+HARNESS+"\n"+REPORT+"\nreport()",default_timeout=30).run()
def send(a):
    return next(b for b in a.button if b.label=="✅ GỬI BÁO CÁO")
def has_send(a):return any(b.label=="✅ GỬI BÁO CÁO" for b in a.button)

class ReportWorkflowUI(unittest.TestCase):
    def test_vc_direct_no_gps_required_then_separate_ktv(self):
        a=app("vc")
        self.assertFalse(a.exception)
        a.session_state["gps_ok"]=False
        a.run()
        self.assertTrue(has_send(a))
        send(a).click().run()
        self.assertFalse(a.exception);self.assertFalse(a.error)
        d=a.session_state["db"]
        self.assertTrue(all(r[7]=="Đã giao hàng" and r[12]==r[5] for r in d["VAN_CHUYEN"]))
        self.assertTrue(all(r[7]=="Chưa lắp" for r in d["LAP_DAT"]))
        self.assertEqual(d["TIEN_DO"][0][4],3);self.assertEqual(d["TIEN_DO"][0][6],0)
        self.assertEqual(len(d["BAO_CAO_TRIEN_KHAI"]),1)
        a.run();self.assertFalse(has_send(a))
        a.session_state["test_team"]="KTV";a.run()
        self.assertFalse(a.exception);self.assertFalse(has_send(a))
        a.session_state["gps_ok"]=True;a.run()
        self.assertTrue(has_send(a));send(a).click().run()
        self.assertFalse(a.exception);self.assertFalse(a.error)
        d=a.session_state["db"]
        self.assertEqual(d["TIEN_DO"][0][7],"Hoàn thành")
        self.assertEqual(len(d["BAO_CAO_TRIEN_KHAI"]),2)
        self.assertEqual(len(d["NHAT_KY_HE_THONG"]),2)
    def test_ktv_cannot_install_before_delivery(self):
        a=app("ktv");self.assertFalse(a.exception);self.assertFalse(has_send(a))
        self.assertEqual(len(a.session_state["db"]["BAO_CAO_TRIEN_KHAI"]),0)
    def test_ktv_can_install_from_signed_hub_without_direct_delivery(self):
        a=app("hub");self.assertFalse(a.exception);self.assertTrue(has_send(a))
        send(a).click().run();self.assertFalse(a.exception);self.assertFalse(a.error)
        d=a.session_state["db"]
        self.assertTrue(all(r[7]=="Chưa giao" for r in d["VAN_CHUYEN"]))
        self.assertTrue(all(r[7]=="Đã lắp đặt" for r in d["LAP_DAT"]))
        self.assertEqual(len(d["BAN_GIAO_TAP_KET"]),3)
        self.assertEqual(d["TIEN_DO"][0][7],"Hoàn thành")
    def test_combined_team_two_separate_reports(self):
        a=app("combined");self.assertFalse(a.exception)
        next(r for r in a.radio if r.label=="Loại báo cáo").set_value("Đã lắp đặt").run()
        self.assertFalse(has_send(a))
        next(r for r in a.radio if r.label=="Loại báo cáo").set_value("Đã giao hàng").run()
        send(a).click().run();self.assertFalse(a.exception);self.assertFalse(a.error)
        a.run();self.assertFalse(a.exception)
        self.assertEqual(next(r for r in a.radio if r.label=="Loại báo cáo").value,"Đã lắp đặt")
        send(a).click().run();self.assertFalse(a.exception);self.assertFalse(a.error)
        self.assertEqual([r[5] for r in a.session_state["db"]["BAO_CAO_TRIEN_KHAI"]],["Đã giao hàng","Đã lắp đặt"])
    def test_no_photo_or_drive_permission_no_submit(self):
        a=app("vc");a.session_state["photo_ok"]=False;a.run()
        self.assertFalse(a.exception);self.assertFalse(has_send(a))
        a.session_state["photo_ok"]=True;a.session_state["drive_ok"]=False;a.run()
        self.assertFalse(a.exception);self.assertFalse(has_send(a))
        self.assertEqual(a.session_state["uploads"],0)

    def test_combined_team_single_confirmation_atomic_completion(self):
        a=app("combined");self.assertFalse(a.exception)
        mode=next(r for r in a.radio if r.label=="Loại báo cáo")
        self.assertIn("Đã giao hàng và lắp đặt xong",mode.options)
        mode.set_value("Đã giao hàng và lắp đặt xong").run()
        self.assertFalse(has_send(a))
        a.session_state["gps_ok"]=False;a.run()
        self.assertFalse(has_send(a))
        a.session_state["gps_ok"]=True;a.run()
        next(c for c in a.checkbox if c.label.startswith("Tôi xác nhận đã giao đủ")).check().run()
        self.assertTrue(has_send(a))
        send(a).click().run();self.assertFalse(a.exception);self.assertFalse(a.error)
        d=a.session_state["db"]
        self.assertTrue(all(r[7]=="Đã giao hàng" and r[12]==r[5] for r in d["VAN_CHUYEN"]))
        self.assertTrue(all(r[7]=="Đã lắp đặt" and r[12]==r[5] for r in d["LAP_DAT"]))
        self.assertEqual([r[5] for r in d["BAO_CAO_TRIEN_KHAI"]],["Đã giao hàng","Đã lắp đặt"])
        self.assertEqual(len(d["TIEN_DO"]),1)
        self.assertEqual(d["TIEN_DO"][0][4],3)
        self.assertEqual(d["TIEN_DO"][0][6],3)
        self.assertEqual(d["TIEN_DO"][0][7],"Hoàn thành")
        self.assertEqual(len(d["NHAT_KY_HE_THONG"]),2)
        self.assertEqual(a.session_state["uploads"],1)
        a.run();self.assertFalse(has_send(a))
    def test_combined_option_excluded_for_separate_teams(self):
        a=app("vc");self.assertFalse(a.exception)
        mode=next(r for r in a.radio if r.label=="Loại báo cáo")
        self.assertNotIn("Đã giao hàng và lắp đặt xong",mode.options)
    def test_combined_option_excluded_after_any_delivery(self):
        a=app("combined")
        next(r for r in a.radio if r.label=="Loại báo cáo").set_value("Đã giao hàng").run()
        send(a).click().run();a.run()
        self.assertFalse(a.exception)
        mode=next(r for r in a.radio if r.label=="Loại báo cáo")
        self.assertNotIn("Đã giao hàng và lắp đặt xong",mode.options)
