"""Presentation-only dashboard for ADMIN. All counts come from build_progress."""
from html import escape
import streamlit as st
import pandas as pd
from preview_leadership import display_amount

CARDS=(
    ("sites","Điểm dự án","#5b3924"),
    ("sites_allocated","Đã phân bổ hàng","#ad791c"),
    ("sites_delivered","Vận chuyển giao tận xã đủ","#b66b25"),
    ("sites_installed","Đã lắp đặt xong","#8b492c"),
    ("sites_vc_hub_done","Vận chuyển bàn giao tập kết đủ","#bc531f"),
    ("sites_at_hub","Kỹ thuật viên nhận tập kết đủ","#775338"),
)
PREDICATES={
    "sites":lambda p:True,
    "sites_allocated":lambda p:bool(p["sku_count"]),
    "sites_delivered":lambda p:p["delivery_full"],
    "sites_installed":lambda p:p["installation_full"],
    "sites_vc_hub_done":lambda p:p["vc_hub_full"],
    "sites_at_hub":lambda p:p["hub_received_full"],
}
def detail_sites(progress,key):
    if key not in PREDICATES:
        raise ValueError("Chỉ số không hợp lệ.")
    rows=[p for p in progress["sites"] if PREDICATES[key](p)]
    if len(rows)!=progress["metrics"][key]:
        raise ValueError("Số liệu chi tiết không khớp tổng hợp.")
    return rows

def point_table(rows,key):
    return [{
        "Địa điểm":p["name"],"Mã điểm":p["point_id"],
        "Trạng thái":p["status"],"SKU phân bổ":p["sku_count"],
        "Vận chuyển đủ SKU":f'{p["vc_done"]}/{p["sku_count"]}',
        "Lắp đặt đủ SKU":f'{p["ld_done"]}/{p["sku_count"]}',
        "Vận chuyển giao tập kết":"Đủ" if p["vc_hub_full"] else "Chưa đủ",
        "Kỹ thuật viên nhận tập kết":"Đủ" if p["hub_received_full"] else "Chưa đủ",
        "Đội vận chuyển":", ".join(p["vc_teams"]),
        "Đội kỹ thuật viên":", ".join(p["ld_teams"]),
        "Dự án":p["project"],
    } for p in rows]

def sku_table(point):
    return [{
        "SKU":s["sku"],"Số lượng phân bổ":display_amount(s["planned"]),
        "Vận chuyển giao tận xã":display_amount(s["delivered"]),
        "Vận chuyển giao tập kết":display_amount(s["vc_hub"]),
        "Kỹ thuật viên nhận tập kết":display_amount(s["hub"]),
        "Số lượng đã lắp đặt":display_amount(s["installed"]),
        "Đội vận chuyển":", ".join(s["vc_team_names"]),
        "Đội kỹ thuật viên":", ".join(s["ld_team_names"]),
    } for s in point["skus"]]

def ring_html(metrics):
    total=int(metrics["sites"])
    rings=[]
    for key,label,color in CARDS[1:]:
        value=int(metrics[key])
        percent=value/total*100 if total else 0
        # Keep the exact count and ratio even for a very small wedge.
        pct=f"{percent:.1f}%"
        ratio=f"{value}/{total}"
        title=f"{label}: {ratio} ({pct})"
        rings.append(
            f'<div class="tdv-ring-cell"><div class="tdv-ring-label">{escape(label)}</div>'
            f'<div class="tdv-ring" role="img" aria-label="{escape(title,quote=True)}" '
            f'style="--p:{max(0,min(100,percent)):.6f}%;--c:{color}">'
            f'<div class="tdv-ring-inner"><b>{pct}</b><span>{ratio}</span></div></div>'
            f'<div class="tdv-ring-remaining">Còn {total-value} điểm</div></div>')
    return '<div class="tdv-ring-panel"><div class="tdv-ring-heading">TIẾN ĐỘ THEO ĐIỂM</div><div class="tdv-ring-grid">'+''.join(rings)+'</div></div>'

CSS="""<style>
.st-key-admin_progress_kpis [data-testid="stButton"] button {
    width:100%; min-height:88px!important; padding:10px!important;
    background:#faf3e4; border:1px solid #dfcbb0; border-radius:9px;
    color:#5b3924; text-align:center; justify-content:center;
}
.st-key-admin_progress_kpis [data-testid="stButton"] button:hover {background:#f2e2c7;border-color:#ad791c;}
.st-key-admin_progress_kpis [data-testid="stButton"] button[kind="primary"] {background:#ecd6ac;color:#5b3924;border:2px solid #ad791c;}
.st-key-admin_progress_kpis [data-testid="stButton"] button p {font-size:19px!important;font-weight:650!important;line-height:1.35!important;text-align:center;}
.st-key-admin_progress_kpis [data-testid="stButton"] button strong {font-size:29px!important;line-height:1.18;color:#5b3924;}
.tdv-ring-panel{padding:10px 12px 12px;background:#faf3e4;border:1px solid #dfcbb0;border-radius:9px;color:#5b3924;}
.tdv-ring-heading{font-size:17px;letter-spacing:.015em;font-weight:800;padding-bottom:8px;border-bottom:1px solid #e5d5ba;}
.tdv-ring-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;padding-top:8px;}
.tdv-ring-cell{text-align:center;min-width:0;display:flex;flex-direction:column;align-items:center;gap:5px;}
.tdv-ring-label{font-size:15px;line-height:1.3;min-height:40px;display:flex;align-items:center;justify-content:center;font-weight:650;}
.tdv-ring{width:min(132px,100%);aspect-ratio:1;border-radius:50%;background:conic-gradient(var(--c) var(--p),#e5d9c5 0);display:grid;place-items:center;}
.tdv-ring-inner{width:76%;height:76%;border-radius:50%;background:#fffdf8;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;}
.tdv-ring-inner b{font-size:25px;line-height:1.05;color:#5b3924;}
.tdv-ring-inner span,.tdv-ring-remaining{font-size:14px;line-height:1.3;color:#70563e;}
@media(max-width:850px){.tdv-ring-grid{grid-template-columns:repeat(3,minmax(0,1fr));}.tdv-ring{width:min(114px,100%);} .tdv-ring-inner b{font-size:21px;}}
@media(max-width:480px){.tdv-ring-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
/* Readability overrides apply only while the ADMIN dashboard is mounted. */
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) h3 {font-size:1.5rem!important;}
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) [data-testid="stCaptionContainer"] p {font-size:.9rem!important;line-height:1.4!important;}
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) [data-testid="stSelectbox"] label p,
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) [data-testid="stSelectbox"] div[data-baseweb="select"] *,
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) [data-testid="stTextInput"] input,
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) [data-testid="stButton"] button p {font-size:1rem!important;}
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) .st-key-admin_progress_kpis [data-testid="stButton"] button {min-height:88px!important;}
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) .st-key-admin_progress_kpis [data-testid="stButton"] button p {font-size:19px!important;font-weight:650!important;}
@media(max-width:480px){
 .tdv-ring-label{font-size:14px;min-height:36px;}
 .tdv-ring-inner span,.tdv-ring-remaining{font-size:12px;}
}
.tdv-ring-panel{margin-bottom:8px;}
.tdv-detail-heading{font-size:18px;font-weight:750;color:#5b3924;line-height:1.5;margin:4px 0;}
.tdv-admin-table{overflow:auto;max-height:310px;border:1px solid #dfcbb0;border-radius:8px;}
.tdv-admin-table table{width:100%;border-collapse:separate;border-spacing:0;font-size:15px!important;line-height:1.45;color:#332a22;}
.tdv-admin-table th,.tdv-admin-table td{font-size:15px!important;padding:8px 9px!important;white-space:nowrap;border-bottom:1px solid #e5d5ba;}
.tdv-admin-table th{position:sticky;top:0;background:#f2e2c7;font-weight:750!important;color:#5b3924;z-index:1;}
.tdv-admin-table td{font-weight:600!important;background:#fffdf8;}
.tdv-admin-table tbody tr:nth-child(even) td{background:#faf3e4;}
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) [data-testid="stTextInput"] input{font-size:16px!important;font-weight:600;}
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) [data-testid="stExpander"] summary p{font-size:16px!important;font-weight:650!important;}
</style>"""

def readable_table(frame):
    return '<div class="tdv-admin-table">'+frame.to_html(index=False,escape=True,border=0,na_rep="")+'</div>'

def render_admin_dashboard(progress,project):
    """Only read already-calculated metrics; all selection state is UI-local."""
    st.markdown(CSS,unsafe_allow_html=True)
    state_key="admin_progress_selected_metric"
    selected=st.session_state.get(state_key,"sites_installed")
    if selected not in PREDICATES:
        selected="sites_installed"
    st.caption("Bấm vào một ô chỉ số để xem danh sách điểm tương ứng.")
    with st.container(key="admin_progress_kpis"):
        cols=st.columns(3)
        for i,(key,label,_) in enumerate(CARDS):
            with cols[i%3]:
                if st.button(f'**{progress["metrics"][key]}**  \n{label}',
                    key="admin_kpi_"+key,type="primary" if selected==key else "secondary",
                    use_container_width=True):
                    st.session_state[state_key]=key
                    st.rerun()
    st.markdown(ring_html(progress["metrics"]),unsafe_allow_html=True)
    # Explain the counting convention in a collapsed help item, not on top of the chart.
    with st.expander("Cách tính tiến độ",expanded=False):
        st.write("Tập kết tính theo điểm đủ SKU, không phải số chuyến. Các nhóm có thể trùng nhau; không cộng các vòng tròn thành tổng.")
    label=next(label for key,label,_ in CARDS if key==selected)
    rows=detail_sites(progress,selected)
    st.markdown(f'<div class="tdv-detail-heading">CHI TIẾT · {escape(label)} · {len(rows)} điểm</div>',unsafe_allow_html=True)
    if not rows:
        st.info("Chưa có điểm thuộc chỉ số này.")
        return
    q=st.text_input("Tìm trong danh sách",placeholder="Gõ tên xã, mã điểm, đội…",
        key=f"admin_progress_filter_{project}_{selected}",label_visibility="collapsed").strip().casefold()
    filtered=[p for p in rows if not q or q in " ".join([p["name"],p["point_id"],*p["vc_teams"],*p["ld_teams"]]).casefold()]
    if not filtered:
        st.info("Không có điểm khớp nội dung tìm kiếm.")
        return
    table=pd.DataFrame(point_table(filtered,selected))
    st.markdown(readable_table(table),unsafe_allow_html=True)
    with st.expander("Bảng tương tác – sắp xếp, sao chép",expanded=False):
        st.dataframe(table,hide_index=True,use_container_width=True,height=min(310,40+35*len(filtered)))
    with st.expander("Xem số lượng từng SKU tại một điểm",expanded=False):
        index={p["point_id"]:p for p in filtered}
        point=st.selectbox("Chọn điểm",list(index),
            format_func=lambda pid:index[pid]["name"]+" • "+pid,
            key=f"admin_progress_point_{project}_{selected}")
        if index[point]["skus"]:
            st.markdown(readable_table(pd.DataFrame(sku_table(index[point]))),unsafe_allow_html=True)
        else:
            st.info("Điểm chưa có SKU phân bổ.")
