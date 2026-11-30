"""Smoke tests for the empty-data test entrypoint, without external services."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
APP=Path(__file__).resolve().parents[1]/"v2_test_app.py"

class V2EntryTests(unittest.TestCase):
    def test_new_project_and_navigation(self):
        app=AppTest.from_file(str(APP),default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["v2_workflow_state"]["project"],"")
        app.text_input[0].set_value("TEST")
        next(b for b in app.button if b.label=="Tạo dự án thử").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["v2_workflow_state"]["project"],"TEST")
        next(x for x in app.text_input if x.label=="Mã điểm").set_value("P1")
        next(x for x in app.text_input if x.label=="Tên đơn vị").set_value("Xã thử")
        next(b for b in app.button if b.label=="Thêm một điểm").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["v2_workflow_state"]["sites"]["P1"]["pc"],6)
        nav=next(r for r in app.selectbox if r.label=="CHỌN CHỨC NĂNG")
        nav.set_value("2. Danh mục và nhập kho").run()
        self.assertFalse(app.exception)
        next(x for x in app.text_input if x.label=="SKU").set_value("SW")
        next(x for x in app.text_input if x.label=="Tên hàng").set_value("Switch")
        next(x for x in app.text_input if x.label=="ĐVT").set_value("Chiếc")
        next(b for b in app.button if b.label=="Lưu danh mục SKU").click().run()
        self.assertFalse(app.exception)
        next(x for x in app.number_input if x.label=="Số lượng thực nhận").set_value(1)
        next(b for b in app.button if b.label=="Ghi phiếu nhập").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state["v2_workflow_state"]["receipts"]),1)
        for menu in ["3. Định mức hồ sơ thầu","4. Phân bổ và thu hồi","5. Đội và phân công","6. Báo cáo và bàn giao","7. Tiến độ và đối soát"]:
            next(r for r in app.selectbox if r.label=="CHỌN CHỨC NĂNG").set_value(menu).run()
            self.assertFalse(app.exception,menu)
if __name__=="__main__":unittest.main()
