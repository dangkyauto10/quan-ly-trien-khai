"""Presentation-only dashboard for ADMIN. All counts come from build_progress."""
from html import escape
import streamlit as st
import pandas as pd
from preview_leadership import display_amount

CARDS=(
    ("sites","Điểm dự án","#5b3924"),
    ("sites_allocated","Đã phân bổ hàng","#ad791c"),
    ("sites_delivered","VC giao tận xã đủ","#b66b25"),
    ("sites_installed","LĐ đã lắp đủ","#8b492c"),
    ("sites_vc_hub_done","VC bàn giao tập kết đủ","#bc531f"),
    ("sites_at_hub","KTV nhận tập kết đủ","#775338"),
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
        "VC đủ SKU":f'{p["vc_done"]}/{p["sku_count"]}',
        "LĐ đủ SKU":f'{p["ld_done"]}/{p["sku_count"]}',
        "VC giao tập kết":"Đủ" if p["vc_hub_full"] else "Chưa đủ",
        "KTV nhận tập kết":"Đủ" if p["hub_received_full"] else "Chưa đủ",
        "Đội VC":", ".join(p["vc_teams"]),
        "Đội KTV":", ".join(p["ld_teams"]),
        "Dự án":p["project"],
    } for p in rows]

def sku_table(point):
    return [{
        "SKU":s["sku"],"SL phân bổ":display_amount(s["planned"]),
        "VC giao tận xã":display_amount(s["delivered"]),
        "VC giao tập kết":display_amount(s["vc_hub"]),
        "KTV nhận tập kết":display_amount(s["hub"]),
        "SL đã lắp":display_amount(s["installed"]),
        "Đội VC":", ".join(s["vc_team_names"]),
        "Đội KTV":", ".join(s["ld_team_names"]),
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
    color:#5b3924; text-align:left; justify-content:flex-start;
}
.st-key-admin_progress_kpis [data-testid="stButton"] button:hover {background:#f2e2c7;border-color:#ad791c;}
.st-key-admin_progress_kpis [data-testid="stButton"] button[kind="primary"] {background:#ecd6ac;color:#5b3924;border:2px solid #ad791c;}
.st-key-admin_progress_kpis [data-testid="stButton"] button p {font-size:16px!important;line-height:1.35!important;text-align:left;}
.st-key-admin_progress_kpis [data-testid="stButton"] button strong {font-size:34px!important;line-height:1.12;color:#5b3924;}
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
[data-testid="stMainBlockContainer"]:has(.st-key-admin_progress_kpis) .st-key-admin_progress_kpis [data-testid="stButton"] button p {font-size:1rem!important;}
@media(max-width:480px){
 .tdv-ring-label{font-size:14px;min-height:36px;}
 .tdv-ring-inner span,.tdv-ring-remaining{font-size:12px;}
}
</style>"""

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
    st.caption("Tập kết tính theo điểm đủ SKU, không phải số chuyến. Các nhóm có thể trùng nhau; không cộng các vòng tròn thành tổng.")
    label=next(label for key,label,_ in CARDS if key==selected)
    rows=detail_sites(progress,selected)
    st.markdown(f"**CHI TIẾT · {label} · {len(rows)} điểm**")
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
    st.dataframe(table,hide_index=True,use_container_width=True,height=min(310,40+35*len(filtered)))
    with st.expander("Xem số lượng từng SKU tại một điểm",expanded=False):
        index={p["point_id"]:p for p in filtered}
        point=st.selectbox("Chọn điểm",list(index),
            format_func=lambda pid:index[pid]["name"]+" • "+pid,
            key=f"admin_progress_point_{project}_{selected}")
        if index[point]["skus"]:
            st.dataframe(sku_table(index[point]),hide_index=True,use_container_width=True)
        else:
            st.info("Điểm chưa có SKU phân bổ.")
