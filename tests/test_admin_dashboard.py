import unittest
from copy import deepcopy
from streamlit.testing.v1 import AppTest
from preview_leadership import build_progress
from preview_admin_dashboard import CARDS, detail_sites, sku_table, ring_html, readable_table

def sample():
    p="DA880"
    sites=[{"Mã dự án":p,"Mã điểm":str(i),"Tên xã/phường/đơn vị":"Điểm "+str(i)} for i in range(136)]
    alloc=[];vc=[];ld=[];hub=[]
    for i in range(136):
        for j in range(3):
            base={"Mã dự án":p,"Mã điểm":str(i),"SKU":str(j)}
            alloc.append({**base,"SL phân bổ":1,"Tên hàng hóa":"Hàng","ĐVT":"Chiếc"})
            vc.append({**base,"Mã nhiệm vụ VC":f"V{i}-{j}","SL giao":1,"Mã đội VC":"VC",
                       "SL thực tế":1 if i<3 else "","Trạng thái":"Đã giao hàng" if i<3 else "Chưa giao"})
            ld.append({**base,"Mã nhiệm vụ LD":f"L{i}-{j}","SL lắp":1,"Mã đội KTV":"LD",
                       "SL thực tế":1 if i<4 else "","Trạng thái":"Đã lắp đặt" if i<4 else "Chưa lắp"})
            if i==3:
                hub.append({**base,"Mã đội VC giao":"VC","Mã đội KTV nhận":"LD",
                    "SL KTV thực nhận":1,"Số biên bản giấy":"TEST","Link ảnh biên bản ký":"TEST",
                    "Trạng thái":"KTV đã nhận tại tập kết"})
    teams=[{"Mã dự án":p,"Mã đội":"VC","Tên đội/đội trưởng":"Vận chuyển"},
           {"Mã dự án":p,"Mã đội":"LD","Tên đội/đội trưởng":"Lắp đặt"}]
    return build_progress(p,[{"Mã dự án":p}],sites,[],alloc,vc,ld,[],teams,hub)

class AdminDashboardTests(unittest.TestCase):
    def test_exact_membership_and_immutable_snapshot(self):
        v=sample();before=deepcopy(v)
        expected=[136,136,3,4,1,1]
        for (key,_,_),count in zip(CARDS,expected):
            rows=detail_sites(v,key)
            self.assertEqual(len(rows),count)
            if key in ("sites_at_hub","sites_vc_hub_done"):
                self.assertEqual([x["point_id"] for x in rows],["3"])
        self.assertEqual(len(sku_table(detail_sites(v,"sites_installed")[0])),3)
        self.assertEqual(v,before)
    def test_empty_rings(self):
        self.assertIn("0/0",ring_html({k:0 for k,_,_ in CARDS}))
    def test_interactive_click_filters_and_details(self):
        app=AppTest.from_string("""
from preview_admin_dashboard import render_admin_dashboard
from test_admin_dashboard import sample
render_admin_dashboard(sample(),"DA880")
""").run()
        self.assertFalse(app.exception)
        for key,count in [("sites_delivered",3),("sites_installed",4),("sites_vc_hub_done",1),("sites_at_hub",1),("sites_allocated",136)]:
            app.button(key="admin_kpi_"+key).click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe[0].value),count)
        app.text_input(key="admin_progress_filter_DA880_sites_allocated").set_value("Điểm 12").run()
        self.assertFalse(app.exception)
        self.assertTrue(len(app.dataframe[0].value)<136)


    def test_readable_table_escapes_and_preserves_rows(self):
        import pandas as pd
        markup=readable_table(pd.DataFrame([{"Điểm":"<script>alert(1)</script>"},{"Điểm":"Xã A"}]))
        self.assertIn("&lt;script&gt;",markup)
        self.assertNotIn("<script>",markup)
        import re
        self.assertEqual(len(re.findall(r"<tr(?:\s[^>]*)?>",markup)),3)
        self.assertEqual(markup.split("<tbody>",1)[1].count("<tr>"),2)
