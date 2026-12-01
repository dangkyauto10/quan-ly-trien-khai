import ast
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from preview_quick_directions import navigation_points, navigation_html, coordinates

ROOT=Path(__file__).resolve().parents[1]
def site(pid,name,project="DA880",active="Hoạt động",lat="",lon=""):
    return {"Mã điểm":pid,"Tên xã/phường/đơn vị":name,"Mã dự án":project,
            "Trạng thái":active,"Tỉnh/Thành":"Tuyên Quang","Vĩ độ":lat,"Kinh độ":lon}
class QuickDirectionsTests(unittest.TestCase):
    def test_project_scope_assignment_and_valid_pins(self):
        rows=[site("1","Xã Đồng Văn",lat="23.12345678",lon="105.98765432"),
              site("2","Xã Lũng Cú"),site("3","Xã Sà Phìn","OTHER"),
              site("4","Tạm dừng",active="Tạm dừng")]
        points=navigation_points(rows,"DA880",{("DA880","2")})
        self.assertEqual([r["id"] for r in points],["2","1"])
        self.assertIn("Việt Nam",points[0]["destination"])
        self.assertFalse(points[0]["verified_pin"])
        self.assertEqual(points[1]["destination"],"23.12345678,105.98765432")
        for pair in [("nan","105"),("91","0"),("23","181"),("",""),(None,0)]:
            self.assertIsNone(coordinates(*pair))
    def test_payload_cannot_close_script(self):
        points=navigation_points([site("1","</script><img src=x>")])
        html=navigation_html(points)
        self.assertEqual(html.lower().count("</script>"),1)
        self.assertNotIn("<img src=x>",html)
    def test_main_report_route_remains_intact(self):
        src=(ROOT/"preview_app.py").read_text(encoding="utf-8")
        tree=ast.parse(src)
        main=ast.get_source_segment(src,next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main"))
        self.assertIn("directions(compact=True)",main)
        self.assertIn("report()",main)
        self.assertLess(main.index("directions(compact=True)"),main.index("report()"))
    @unittest.skipUnless(shutil.which("node"),"Node unavailable")
    def test_real_browser_script_search_gps_and_maps_link(self):
        points=navigation_points([site("1","Xã Đồng Văn"),site("2","Xã Lũng Cú"),
                                 site("3","Xã Sà Phìn")],"DA880",{("DA880","2")})
        js=re.search(r"<script>(.*?)</script>",navigation_html(points),re.S).group(1)
        setup=r"""
const assert=require("node:assert/strict");
const elements={};
function el(){return {value:"",textContent:"",children:[],listeners:{},attributes:{},
 setAttribute(k,v){this.attributes[k]=v},removeAttribute(k){delete this[k]},addEventListener(k,v){this.listeners[k]=v},
 replaceChildren(){this.children=[]},appendChild(c){this.children.push(c)},querySelector(){return this.children[0]},click(){this.listeners.click?.({preventDefault(){}})}}}
global.document={getElementById(id){return elements[id]??=el()},createElement(){return el()}};
global.window={};window.parent=window;
Object.defineProperty(global,"navigator",{value:{geolocation:{getCurrentPosition(ok){ok({coords:{latitude:22.123,longitude:105.456}})}}},configurable:true});
"""
        checks=r"""
assert.equal(matches("lung cu")[0].id,"2");
assert.equal(matches("dong van")[0].id,"1");
assert.equal(matches("sa phin")[0].id,"3");
assert.equal(matches("nonexistent").length,0);
assert.match(gps.textContent,/Đã định vị/);
q.value="dong van";render();assert.equal(results.children.length,1);results.children[0].click();
assert.equal(selected.id,"1");assert.equal(new URL(go.href).searchParams.get("origin"),"22.123,105.456");
assert.equal(new URL(go.href).searchParams.get("destination"),points.find(p=>p.id==="1").destination);
assert.equal(new URL(routeURL(selected,null)).searchParams.has("origin"),false);
assert.equal(new URL(routeURL(selected,{lat:22,lon:105,at:0},100000)).searchParams.has("origin"),false);
navigator.geolocation.getCurrentPosition=(ok,err)=>err();locate();assert.equal(new URL(go.href).searchParams.has("origin"),false);
q.value="sa phin";render();assert.equal(go.attributes["aria-disabled"],"true");
results.children[0].click();assert.equal(selected.id,"3");
"""
        result=subprocess.run(["node","-"],input=setup+js+checks,text=True,capture_output=True,timeout=20)
        self.assertEqual(result.returncode,0,result.stderr)
