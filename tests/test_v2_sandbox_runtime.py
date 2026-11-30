"""Run the real sandbox UI without any Google credentials or network calls."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "v2_sandbox_app.py"

class SandboxRuntimeTests(unittest.TestCase):
    def test_admin_assign_and_two_phase_report(self):
        app = AppTest.from_file(str(APP), default_timeout=20).run()
        self.assertFalse(app.exception)
        app.selectbox(key="assign-0-GD1").set_value("Đội mạng A")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        app.radio[1].set_value("GD2").run()
        app.selectbox(key="assign-0-GD2").set_value("Đội PC A")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        app.radio[0].set_value("KTV – Báo cáo").run()
        app.selectbox(key="actor").set_value("Đội PC A").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Chưa đủ điều kiện" in i.value for i in app.info))
        app.radio[1].set_value("GD1").run()
        app.selectbox(key="actor").set_value("Đội mạng A").run()
        app.number_input[0].set_value(1)
        app.number_input[1].set_value(2)
        app.checkbox[0].check()
        app.checkbox[1].check()
        next(b for b in app.button if b.label=="Lưu kết quả GĐ1 giả lập").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["v2_states"][0].network.outlets_tested,2)
        self.assertTrue(app.session_state["v2_states"][0].network.handover_confirmed)
        app.radio[1].set_value("GD2").run()
        app.selectbox(key="actor").set_value("Đội PC A").run()
        app.number_input[0].set_value(2)
        app.number_input[1].set_value(2)
        app.checkbox[0].check()
        next(b for b in app.button if b.label=="Lưu kết quả GĐ2 giả lập").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state["v2_states"][0].pc.handover_confirmed)
        self.assertEqual(app.session_state["v2_states"][0].pc.complete_sets_installed,2)
        next(b for b in app.button if b.label=="Reset riêng dữ liệu giả lập trong phiên").click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.session_state["v2_states"][0].pc.handover_confirmed)

if __name__=="__main__":
    unittest.main()
