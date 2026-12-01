"""Exercise real Streamlit approval widgets with isolated, fake Sheets."""
import unittest
from streamlit.testing.v1 import AppTest
from preview_approval_ui import registered_site_defaults

APP = """
import streamlit as st
from types import SimpleNamespace
from test_da880_team_workflow_replay import Replay, IDS, P
from preview_approval_ui import render_pending_approvals
if "fixture" not in st.session_state:
    fixture=Replay()
    fixture.setUp()
    fixture.points[3]["Tên xã/phường/đơn vị"]="Báo, phát thanh và truyền hình tỉnh"
    fixture.signup("DK-MOBILE","Vận chuyển & Lắp đặt",[r["Tên xã/phường/đơn vị"] for r in fixture.points[:9]])
    st.session_state.fixture=fixture
f=st.session_state.fixture
def read(tab):
    if tab=="DANH_SACH_DU_AN":return [{"Mã dự án":P}]
    if tab=="DANH_SACH_DIEM":return f.points
    if tab=="KHO_PHAN_BO":
        return [{"Mã dự án":P,"Mã điểm":r["Mã điểm"],"SKU":r["SKU"],"SL phân bổ":r["SL giao"]} for r in f.rows("VAN_CHUYEN")]
    if tab=="BAN_GIAO_TAP_KET":return []
    return f.rows(tab)
read.clear=lambda:None
def sheet(tab):return SimpleNamespace(id=IDS[tab])
def client():return [SimpleNamespace(batch_update=lambda payload:f.apply(payload["requests"]))]
def lookup(rows,key,val):return next((r for r in rows if r.get(key)==val),None)
render_pending_approvals(read_sheet=read,sheet=sheet,client=client,auth=lambda:{"username":"test"},audit=lambda *a:None,lookup=lookup,sheet_datetime_serial=lambda:46356.75,secret_accounts={},current_time=lambda:"now",read_sheet_live=read)
"""
class MobileApprovalTests(unittest.TestCase):
    def test_9_sites_combined_role_actual_ui(self):
        app=AppTest.from_string(APP,default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.multiselect[0].value),9)
        self.assertTrue(app.button[0].disabled)
        app.selectbox[0].set_value("Đã duyệt").run()
        self.assertFalse(app.exception)
        app.checkbox[0].check().run()
        self.assertFalse(app.button[0].disabled)
        # Changing a site invalidates the old confirmation.
        app.multiselect[0].set_value(app.multiselect[0].value[:-1]).run()
        self.assertTrue(app.button[0].disabled)
        app.multiselect[0].set_value([f"P{i:03}" for i in range(1,10)]).run()
        app.checkbox[0].check().run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        f=app.session_state["fixture"]
        self.assertEqual(f.rows("DANG_KY_THANH_VIEN")[0]["Trạng thái duyệt"],"Đã duyệt")
        self.assertEqual(len(f.rows("QUAN_LY_DOI")),1)
        self.assertEqual(sum(bool(r["Mã đội VC"]) for r in f.rows("VAN_CHUYEN")),27)
        self.assertEqual(sum(bool(r["Mã đội KTV"]) for r in f.rows("LAP_DAT")),27)
        self.assertEqual(len(f.rows("TAI_KHOAN_DOI")),0)
    def test_ambiguous_name_not_auto_selected(self):
        sites=[{"Mã điểm":str(i),"Tên xã/phường/đơn vị":n} for i,n in enumerate(["A","B","A, B"])]
        selected,unknown=registered_site_defaults("A, B",sites)
        self.assertEqual(selected,[])
        self.assertTrue(unknown)

class ResponsiveNavigationTests(unittest.TestCase):
    def test_desktop_and_mobile_share_selection(self):
        import ast
        from pathlib import Path
        source=(Path(__file__).resolve().parents[1]/"preview_app.py").read_text(encoding="utf-8")
        tree=ast.parse(source)
        menu=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="menu")
        app_source="""
import streamlit as st
def sync_remembered_login():pass
def auth():return {"username":"test","role":"ADMIN"}
def reconcile_deleted_captains():pass
def read_sheet(tab):return [{"Trạng thái duyệt":"Chờ duyệt"}] if tab=="DANG_KY_THANH_VIEN" else []
"""+ast.get_source_segment(source,menu)+"\nst.write(menu())"
        app=AppTest.from_string(app_source,default_timeout=30).run()
        self.assertFalse(app.exception)
        app.selectbox(key="admin_nav_mobile").set_value("👥 Đăng ký & quản lý đội").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.radio(key="admin_nav_desktop").value,"👥 Đăng ký & quản lý đội")
        app.radio(key="admin_nav_desktop").set_value("📦 Phân bổ").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key="admin_nav_mobile").value,"📦 Phân bổ")
        app.button(key="mobile_open_pending").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key="admin_nav_mobile").value,"👥 Đăng ký & quản lý đội")
