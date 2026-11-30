"""V2 trial from empty data. In-memory only; never connects to production."""
import csv
import base64
from pathlib import Path
import io
import hashlib
import uuid
import streamlit as st
from openpyxl import Workbook, load_workbook
import v2_workflow as w

APP_ICON = Path(__file__).resolve().parent / "assets" / "tdv_icon_144.png"
st.set_page_config(page_title="QUẢN LÝ DỰ ÁN · V2 TEST · 30/11/2026", page_icon=str(APP_ICON), layout="wide", initial_sidebar_state="collapsed")
APP_ICON_DATA = base64.b64encode(APP_ICON.read_bytes()).decode("ascii")
st.markdown("""
<style>
.block-container {
  /* Wide PC workspace for admin tables and project dashboards. */
  max-width: 100% !important;
  width: 100% !important;
  padding: 2.1rem clamp(1rem, 2vw, 2.5rem) 3rem !important;
}
/* Preserve the already-approved compact tablet/phone experience. */
@media (max-width: 900px) {
  .block-container {
    max-width: 720px !important;
    margin-left: auto !important;
    margin-right: auto !important;
  }
}
.tdv-hero {
  box-sizing: border-box;
  width: 100%;
  text-align: center;
  /* Reserve vertical room for Vietnamese accents on all devices.
     Streamlit may otherwise clip the top of a short HTML line. */
  padding: 1.4rem 0.3rem 1rem;
  margin: 0 auto 0.55rem;
  height: auto !important;
  min-height: 9rem;
  overflow: visible !important;
}
.tdv-hero-title {
  font-family: "Times New Roman", Times, serif !important;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  color: #173A73;
  font-weight: 800;
  font-size: clamp(1.55rem, 4.5vw, 2rem);
  line-height: 1.75 !important;
  letter-spacing: 0;
  white-space: normal;
  flex-wrap: wrap;
  min-height: 4rem;
  padding: 0.25rem 0;
  overflow: visible !important;
}
.tdv-hero-name {
  font-family: "Times New Roman", Times, serif !important;
  display: inline-block;
  line-height: 1.8 !important;
  letter-spacing: 0;
  padding: 0.12rem 0;
  overflow: visible !important;
}
.tdv-hero-icon {
  display: block;
  width: 3.15rem;
  height: 3.15rem;
  object-fit: contain;
  flex-shrink: 0;
  background: transparent;
  border-radius: 0;
}
.tdv-hero-subtitle {
  font-family: "Times New Roman", Times, serif !important;
  margin-top: 0.18rem;
  color: #64748b;
  font-size: 0.84rem;
  line-height: 1.6;
}
.tdv-preview-tag {
  display: inline-block;
  margin-top: 0.5rem;
  padding: 0.22rem 0.7rem;
  border: 1px solid #dbe5f2;
  background: #f5f8fc;
  border-radius: 999px;
  color: #526581;
  font-size: 0.66rem;
  line-height: 1.5;
  letter-spacing: 0.02em;
}
@media (max-width: 600px) {
  /* Reserve space for Streamlit Cloud's fixed top bar; keep the brand below it. */
  .block-container {
    padding: 4.5rem 0.65rem 1.25rem !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
  }
  .stApp button, .stApp input, .stApp textarea, .stApp label,
  .stApp select, .stApp [data-testid="stMarkdownContainer"] {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
  }
  .tdv-hero {
    position: sticky;
    top: 4rem;
    z-index: 100;
    background: rgba(255, 255, 255, 0.98);
    padding: 0.22rem 0.25rem 0.28rem;
    margin-bottom: 0.25rem;
    min-height: 0;
    border-bottom: 1px solid #edf2f7;
  }
  .tdv-hero-title {
    font-size: clamp(1.08rem, 4.8vw, 1.32rem);
    font-weight: 700;
    gap: 0.28rem;
    line-height: 1.45 !important;
    min-height: 0;
    padding: 0.08rem 0;
  }
  .tdv-hero-name {
    line-height: 1.45 !important;
    padding: 0.04rem 0;
  }
  .tdv-hero-icon {width: 1.8rem; height: 1.8rem;}
  .tdv-hero-subtitle {display: none;}
  .tdv-preview-tag {
    margin-top: 0.08rem;
    padding: 0.06rem 0.36rem;
    font-size: 0.66rem !important;
  }
  .stApp [data-testid="stVerticalBlock"] {gap: 0.65rem;}
  .stApp [data-testid="stHorizontalBlock"] {gap: 0.5rem;}
  div[data-testid="stMetric"] {
    padding: 8px 10px;
    border-radius: 10px;
  }
  div[data-testid="stForm"] {
    padding: 10px;
    border-radius: 12px;
  }
  .stApp div.stButton > button,
  .stApp div.stLinkButton > a {
    min-height: 44px !important;
    font-size: 1rem !important;
  }
}
h2, h3 {color: #173A73;}
div[data-testid="stMetric"] {
  border: 1px solid #DFEAF5;
  background: #F2F7FC;
  border-radius: 14px;
  padding: 12px 14px;
}
div[data-testid="stForm"] {
  border: 1px solid #D9E5F2;
  border-radius: 16px;
  background: #F8FBFE;
  padding: 16px;
}
div.stButton > button, div.stLinkButton > a {
  border-radius: 11px;
  min-height: 43px;
  font-weight: 700;
}
div.stButton > button[kind="primary"] {
  background: #155EEF;
  color: white;
}
div[data-baseweb="select"] > div {border-radius: 10px;}
input {border-radius: 10px !important;}
/* TDV PREVIEW - TANG CO CHU DE DOC */
.tdv-hero-subtitle {
  font-size: 1.04rem !important;
}
.tdv-preview-tag {
  font-size: 0.95rem !important;
}
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp label {
  font-size: 1.1rem !important;
  line-height: 1.6 !important;
}
.stApp [data-testid="stCaptionContainer"] p {
  font-size: 1rem !important;
}
.stApp input,
.stApp textarea,
.stApp div[data-baseweb="select"] > div,
.stApp div.stButton > button {
  font-size: 1.1rem !important;
}
.stApp div.stButton > button {
  min-height: 48px !important;
}
/* Compact iPhone typography after the app-wide accessibility defaults above. */
@media (max-width: 600px) {
  .tdv-preview-tag {font-size: 0.66rem !important;}
  .stApp [data-testid="stWidgetLabel"] p,
  .stApp [data-testid="stMarkdownContainer"] p,
  .stApp [data-testid="stMarkdownContainer"] li,
  .stApp label {
    font-size: 0.98rem !important;
    line-height: 1.45 !important;
  }
  .stApp [data-testid="stCaptionContainer"] p {font-size: 0.88rem !important;}
  .stApp input,
  .stApp textarea,
  .stApp div[data-baseweb="select"] > div,
  .stApp div.stButton > button {
    font-size: 0.98rem !important;
  }
  .stApp div.stButton > button {min-height: 44px !important;}
}
</style>
""", unsafe_allow_html=True)


st.markdown(f"""
<div class="tdv-hero">
  <div class="tdv-hero-title">
    <img class="tdv-hero-icon" src="data:image/png;base64,{APP_ICON_DATA}" alt="TDV" />
    <span class="tdv-hero-name" lang="vi">QUẢN LÝ DỰ ÁN</span>
  </div>
  <div class="tdv-hero-subtitle">( Hệ thống Điều hành - Triển khai )</div>
  <div class="tdv-preview-tag">V2 · TEST · 30/11/2026</div>
</div>
""", unsafe_allow_html=True)
st.warning("BẢN KIỂM THỬ CÁCH LY • Không kết nối Google Sheets/Drive chính thức. Dữ liệu chỉ tồn tại trong phiên. Không nhập dữ liệu nhạy cảm hoặc dùng để giao việc thật.")
if "v2_workflow_state" not in st.session_state:
    st.session_state.v2_workflow_state = w.initial()
s=st.session_state.v2_workflow_state
if "v2_notice" in st.session_state:st.success(st.session_state.pop("v2_notice"))
def apply(fn,*args):
    try:
        st.session_state.v2_workflow_state=fn(s,*args)
        st.session_state.v2_notice="Đã lưu và kiểm tra dữ liệu trong phiên thử."
        st.rerun()
    except (ValueError,KeyError,TypeError) as exc:st.error(str(exc))
def uid(prefix):return prefix+"-"+uuid.uuid4().hex[:12].upper()
def fmt(x):return format(x,"f").rstrip("0").rstrip(".") if "." in format(x,"f") else format(x,"f")
def point_label(k):return s["sites"][k]["name"]+" • "+k+" • "+str(s["sites"][k]["pc"])+" PC"
def sku_label(k):return k+" • "+s["items"][k]["name"]
def select_points(key):
    counts=sorted({x["pc"] for x in s["sites"].values()})
    group=st.selectbox("Lọc nhóm số PC",["Chọn từng điểm"]+counts,key=key+"group")
    eligible=[k for k,x in s["sites"].items() if group=="Chọn từng điểm" or x["pc"]==group]
    if group!="Chọn từng điểm" and st.checkbox(f"Chọn toàn bộ {len(eligible)} điểm thuộc nhóm {group} PC",key=key+"whole"+str(group)):
        choices=eligible
        with st.expander("Xem danh sách đã chọn"):
            st.dataframe([{"Mã điểm":p,"Tên điểm":point_label(p)} for p in choices],hide_index=True)
    else:
        choices=st.multiselect("Danh sách điểm được chọn",eligible,format_func=point_label,key=key+"points"+str(group))
    return choices
def amount_input(label,item,key=None,value=None):
    if item["integer"]:return st.number_input(label,min_value=0,step=1,value=int(value or 0),key=key)
    return st.number_input(label,min_value=0.0,step=1.0,value=float(value or 0),key=key)
def table(rows):
    if rows:st.dataframe(rows,use_container_width=True,hide_index=True)
    else:st.info("Chưa có dữ liệu.")
def allocation_rows():
    return [{"Điểm":point_label(pid),"SKU":sku,"GĐ":s["items"][sku]["stage"],"Phân bổ":fmt(r["qty"]),"Giao":fmt(r["delivered"]),"Lắp":fmt(r["installed"]),"Đợt":r["batch"]} for (pid,sku),r in s["allocations"].items()]
def template():
    wb=Workbook();ws=wb.active;ws.title="DIA_DIEM";ws.append(["Mã điểm","Tên địa điểm","Số PC"]);out=io.BytesIO();wb.save(out);return out.getvalue()
def parse_excel(upload):
    wb=load_workbook(io.BytesIO(upload.getvalue()),read_only=True,data_only=True)
    try:
        rows=list(wb.active.values)
        if not rows or list(rows[0][:3])!=["Mã điểm","Tên địa điểm","Số PC"]:raise ValueError("Sai tiêu đề. Dùng mẫu Excel.")
        return [(str(a or "").strip(),str(b or "").strip(),c) for a,b,c in (r[:3] for r in rows[1:] if any(v is not None for v in r)) if a is not None or b is not None or c is not None]
    finally:wb.close()
c1,c2=st.columns([3,2])
c1.caption("ADMIN mô phỏng • Dự án: "+(s["project"] or "Chưa tạo")+" • "+str(len(s["sites"]))+" điểm")
with c2:
    with st.expander("📖 Hướng dẫn sử dụng V2"):
        st.markdown("""
1. **Dự án và địa điểm:** tạo mã dự án, nhập Excel có số PC theo từng điểm.
2. **Danh mục và nhập kho:** tạo SKU một lần, nhập bổ sung bằng SKU đã có.
3. **Định mức hồ sơ thầu:** duyệt định mức theo điểm/nhóm số PC, không phụ thuộc số hàng đã nhập.
4. **Phân bổ và thu hồi:** chọn đúng nhóm, đối chiếu số điểm và toàn bộ ma trận, xác nhận. Chỉ thu hồi đợt chưa giao/lắp.
5. **Đội và phân công:** mô phỏng ADMIN phê duyệt, phân công đội VC/GĐ1/GĐ2.
6. **Báo cáo và bàn giao:** mô phỏng đội báo số lượng thực tế, ảnh, GPS, biên bản; GĐ2 chỉ sau bàn giao GĐ1.
7. **Tiến độ và đối soát:** kiểm tra từng giai đoạn, nhật ký và reset dữ liệu thử.
        
**Lưu ý:** TEST chỉ lưu trong phiên, không dùng để giao việc thật, không nhập thông tin nhạy cảm.
""")
menu=st.selectbox("CHỌN CHỨC NĂNG",["1. Dự án và địa điểm","2. Danh mục và nhập kho","3. Định mức hồ sơ thầu","4. Phân bổ và thu hồi","5. Đội và phân công","6. Báo cáo và bàn giao","7. Tiến độ và đối soát"],key="v2_menu")

if menu.startswith("1"):
    if not s["project"]:
        with st.form("project"):
            code=st.text_input("Mã dự án")
            if st.form_submit_button("Tạo dự án thử"):apply(w.project,code)
    else:
        st.subheader("Danh sách địa điểm")
        st.download_button("Tải mẫu danh sách điểm và số PC",template(),"V2_mau_dia_diem.xlsx")
        upload=st.file_uploader("Nạp Excel danh sách điểm",type=["xlsx"])
        if upload and st.button("Kiểm tra và nạp danh sách"):
            try:apply(w.add_sites,parse_excel(upload))
            except Exception as exc:st.error(str(exc))
        with st.form("site"):
            a,b,c=st.columns(3);pid=a.text_input("Mã điểm");name=b.text_input("Tên đơn vị");pc=c.number_input("Số PC kế hoạch",min_value=1,max_value=23,value=6)
            if st.form_submit_button("Thêm một điểm"):apply(w.add_sites,[(pid,name,pc)])
        table([{"Mã điểm":k,"Tên đơn vị":v["name"],"Số PC":v["pc"]} for k,v in s["sites"].items()])
elif not s["project"]:
    st.info("Tạo dự án ở bước 1 trước.")
elif menu.startswith("2"):
    st.subheader("Danh mục SKU và nhập kho")
    with st.expander("Tạo SKU mới",expanded=not s["items"]):
        stage=st.radio("Giai đoạn",["GD1","GD2"],horizontal=True)
        kind=st.selectbox("Nhóm hàng",["SWITCH","CABLE","RJ45","OTHER"] if stage=="GD1" else ["PC","OTHER"],format_func=lambda k:{"SWITCH":"Switch","CABLE":"Dây mạng","RJ45":"Jack RJ45","PC":"Bộ máy tính","OTHER":"Hàng khác"}[k])
        with st.form("newsku"):
            sku=st.text_input("SKU");name=st.text_input("Tên hàng");unit=st.text_input("ĐVT");integer=st.checkbox("Chỉ dùng số nguyên",value=kind!="CABLE")
            if st.form_submit_button("Lưu danh mục SKU"):apply(w.catalog,sku,name,unit,stage,integer,kind)
    if s["items"]:
        sku=st.selectbox("Chọn SKU để nhập bổ sung",list(s["items"]),format_func=sku_label)
        item=s["items"][sku];st.caption(item["name"]+" • "+item["unit"]+" • "+item["stage"])
        with st.form("receipt-"+sku):
            q=amount_input("Số lượng thực nhận",item)
            if st.form_submit_button("Ghi phiếu nhập"):apply(w.receive,sku,q,uid("NK"))
        table([{"SKU":k,"Tên":s["items"][k]["name"],"ĐVT":s["items"][k]["unit"],"Đã nhập":fmt(v["received"]),"Đã phân bổ":fmt(v["allocated"]),"Còn chờ phân bổ":fmt(v["remaining"])} for k,v in w.inventory(s).items()])
elif menu.startswith("3"):
    st.subheader("Định mức được duyệt – độc lập với hàng thực nhận")
    if not s["items"] or not s["sites"]:st.info("Cần danh sách điểm và danh mục SKU.")
    else:
        sku=st.selectbox("SKU cần duyệt định mức",list(s["items"]),format_func=sku_label)
        points=select_points("quota")
        q=amount_input("Định mức mỗi điểm (0 = không cấp)",s["items"][sku])
        expected=st.number_input("Số điểm theo hồ sơ cần cập nhật",min_value=0,step=1,value=0,key="quota_expected")
        st.write("Số điểm đã chọn: ",len(points))
        if st.button("Duyệt định mức cho nhóm",disabled=not points or expected!=len(points)):apply(w.set_quota,sku,{p:q for p in points})
        table([{"Điểm":point_label(k),"SKU":sku,"Định mức":fmt(v["quota"][sku]) if sku in v["quota"] else "Chưa duyệt"} for k,v in s["sites"].items()])
elif menu.startswith("4"):
    st.subheader("Phân bổ đúng định mức và danh sách đã chọn")
    if s["sites"] and s["items"]:
        phase=st.radio("Giai đoạn phân bổ",["GD1","GD2"],horizontal=True)
        skus=st.multiselect("SKU cần phân bổ",[k for k,v in s["items"].items() if v["stage"]==phase],format_func=sku_label,key="alloc_sku_"+phase)
        points=select_points("alloc")
        expected=st.number_input("Số điểm đúng theo danh sách cần phân bổ",min_value=0,step=1,value=0,key="alloc_expected")
        if points and skus:
            try:
                rows=w.preview(s,points,skus)
                st.write(f"{len(set(p for p,_,_ in rows))} điểm • {len(rows)} dòng phân bổ dự kiến")
                table([{"Điểm":point_label(p),"SKU":k,"ĐVT":s["items"][k]["unit"],"SL":fmt(q)} for p,k,q in rows])
                table([{"SKU":k,"Tổng dự kiến":fmt(sum(q for _,x,q in rows if x==k)),"Tồn khả dụng":fmt(w.inventory(s)[k]["remaining"])} for k in skus])
                sign=hashlib.sha256(repr(rows).encode()).hexdigest()[:16]
                ok=st.checkbox("Đã đối chiếu đúng danh sách, định mức và tổng số lượng",key="confirm_"+sign)
                if st.button("XÁC NHẬN PHÂN BỔ",disabled=not ok or expected!=len(set(p for p,_,_ in rows))):apply(w.allocate,points,skus,expected,rows,uid("PB"))
            except ValueError as exc:st.error(str(exc))
    else:st.info("Cần danh sách điểm và danh mục SKU.")
    if s["allocations"]:
        st.divider()
        st.subheader("Điều chỉnh / Thu hồi")
        a=st.selectbox("Dòng điều chỉnh",list(s["allocations"]),format_func=lambda k:point_label(k[0])+" • "+k[1])
        r=s["allocations"][a];q=amount_input("Số mới đã duyệt",s["items"][a[1]],key="adjust_"+str(a),value=r["qty"])
        if st.button("Điều chỉnh định mức và phân bổ",disabled=not q or q==r["qty"]):apply(w.adjust,a[0],a[1],r["qty"],q)
        batch=st.selectbox("Đợt phân bổ cần thu hồi",sorted({r["batch"] for r in s["allocations"].values()}))
        yes=st.checkbox("Xác nhận thu hồi toàn bộ đợt chưa giao/lắp",key="withdraw_"+batch)
        if st.button("Thu hồi đợt",disabled=not yes):apply(w.withdraw,batch)
        table(allocation_rows())
elif menu.startswith("5"):
    st.subheader("Duyệt và phân công đội (mô phỏng ADMIN)")
    with st.form("team"):
        code=st.text_input("Mã đội");name=st.text_input("Tên đội");role=st.selectbox("Nghiệp vụ",["VC","GD1","GD2"])
        if st.form_submit_button("Duyệt đội thử"):apply(w.add_team,code,name,role)
    if s["teams"] and s["sites"]:
        pid=st.selectbox("Địa điểm phân công",list(s["sites"]),format_func=point_label)
        team=st.selectbox("Đội",list(s["teams"]),format_func=lambda k:k+" • "+s["teams"][k]["name"]+" • "+s["teams"][k]["role"])
        if st.button("Phân công"):apply(w.assign_team,pid,s["teams"][team]["role"],team)
    table([{"Điểm":point_label(p),"Nghiệp vụ":r,"Đội":t} for (p,r),t in s["assignments"].items()])
elif menu.startswith("6"):
    st.subheader("Báo cáo thực tế và bàn giao từng giai đoạn")
    st.caption("Mô phỏng tài khoản đội. Ảnh chỉ đếm trong phiên, GPS do người kiểm thử nhập. Chưa lưu chứng từ lên Drive.")
    if not s["teams"] or not s["assignments"]:st.info("Chưa có đội được phân công.")
    else:
        team=st.selectbox("Đội đang thao tác",list(s["teams"]),format_func=lambda k:s["teams"][k]["name"])
        role=s["teams"][team]["role"]
        eligible=[p for p in s["sites"] if s["assignments"].get((p,role))==team]
        if not eligible:st.info("Đội chưa được phân công điểm.")
        else:
            pid=st.selectbox("Điểm báo cáo",eligible,format_func=point_label)
            choices=[k for p,k in s["allocations"] if p==pid and (role=="VC" or s["items"][k]["stage"]==role)]
            if choices:
                sku=st.selectbox("SKU báo cáo",choices,format_func=sku_label)
                r=s["allocations"][(pid,sku)]
                st.write("Đã phân bổ",fmt(r["qty"])," • Đã giao",fmt(r["delivered"])," • Đã lắp",fmt(r["installed"]))
                channel=st.radio("Hình thức giao",["DIRECT","HUB"],format_func=lambda x:"Giao trực tiếp" if x=="DIRECT" else "Bàn giao tập kết",horizontal=True) if role=="VC" else "DIRECT"
                receiver=s["assignments"].get((pid,s["items"][sku]["stage"]),"") if channel=="HUB" else ""
                reference=st.text_input("Số biên bản tập kết",key="hub_ref") if channel=="HUB" else ""
                if channel=="HUB":st.caption("Đội nhận: "+(receiver or "Chưa phân công"))
                with st.form("report-"+pid+role+sku):
                    q=amount_input("Số lượng thực hiện lần này",s["items"][sku])
                    photos=st.file_uploader("Ảnh minh chứng thử (1–5 ảnh)",type=["jpg","jpeg","png"],accept_multiple_files=True)
                    gps=None
                    if role!="VC":
                        lat=st.number_input("Vĩ độ GPS thử",min_value=-90.0,max_value=90.0,value=None,format="%.6f");lon=st.number_input("Kinh độ GPS thử",min_value=-180.0,max_value=180.0,value=None,format="%.6f")
                        if lat is not None and lon is not None:gps=(lat,lon)
                    if st.form_submit_button("Ghi báo cáo thử"):apply(w.report,pid,role,team,sku,q,uid("BC"),len(photos or []),gps,channel,reference,receiver)
            else:st.info("Chưa có SKU phân bổ phù hợp.")
            if role!="VC":
                with st.form("accept-"+pid+role):
                    tested=st.number_input("Số điểm mạng/PC kiểm tra đạt",min_value=0,max_value=s["sites"][pid]["pc"],step=1)
                    checked=st.checkbox("Đã kiểm tra và ký bàn giao")
                    uplink=st.checkbox("Đã kiểm tra uplink và thông mạng") if role=="GD1" else False
                    ref=st.text_input("Số biên bản giai đoạn")
                    if st.form_submit_button("Xác nhận hoàn thành giai đoạn"):apply(w.handover,pid,role,team,checked,ref,tested,uplink)
else:
    st.subheader("Tiến độ và đối soát")
    a,b,c,d=st.columns(4);a.metric("Điểm dự án",len(s["sites"]));b.metric("Xong GĐ1",sum(w.done(s,p,"GD1") for p in s["sites"]));c.metric("Chờ GĐ2",sum(w.done(s,p,"GD1") and not w.done(s,p,"GD2") for p in s["sites"]));d.metric("Xong cả hai",sum(w.done(s,p,"GD1") and w.done(s,p,"GD2") for p in s["sites"]))
    table([{"Điểm":point_label(p),"GĐ1":"Hoàn thành" if w.done(s,p,"GD1") else "Chưa hoàn thành","GĐ2":"Hoàn thành" if w.done(s,p,"GD2") else "Chưa hoàn thành","PC kế hoạch":r["pc"]} for p,r in s["sites"].items()])
    table(allocation_rows());st.subheader("Nhật ký thử");table(s["audit"])
    data=io.StringIO();writer=csv.DictWriter(data,fieldnames=["action","detail"]);writer.writeheader();writer.writerows(s["audit"]);st.download_button("Tải nhật ký thử",data.getvalue().encode("utf-8-sig"),"nhat_ky_V2.csv")
    if st.checkbox("Xác nhận xóa riêng dữ liệu thử trong phiên"):
        if st.button("Reset phiên thử"):
            st.session_state.v2_workflow_state=w.initial();st.rerun()
