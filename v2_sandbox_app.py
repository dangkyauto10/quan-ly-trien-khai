"""Isolated V2 prototype: no Google API, no Drive, no real project data."""
from uuid import uuid4
import streamlit as st
from v2_phase_rules import SitePlan, NetworkReport, PCReport, phase_progress, summarize
from v2_phase_assignment import NETWORK, PC, Team, SiteState, assign, submit

st.set_page_config(page_title="V2 - KIỂM THỬ CÁCH LY", layout="wide")
st.title("QUẢN LÝ TRIỂN KHAI V2")
st.warning("BẢN KIỂM THỬ CÁCH LY — dữ liệu giả lập trong phiên, không đọc/ghi Google Sheets hoặc Drive. Không dùng báo cáo thật.")
st.caption("Mẫu kiểm thử nghiệp vụ hai giai đoạn, chưa thay thế các chức năng APP chính thức.")
qtys = (2, 3, 4, 5, 6, 12, 13, 15)
teams = {code: Team("TEST-V2", code, frozenset(phases)) for code, phases in (
    ("Đội mạng A", (NETWORK,)), ("Đội mạng B", (NETWORK,)),
    ("Đội PC A", (PC,)), ("Đội PC B", (PC,)),
    ("Đội tổng hợp", (NETWORK, PC)))}
def initial_states():
    return {i: SiteState(SitePlan("TEST-V2", f"TEST-{i+1:02d}", q))
            for i,q in enumerate(qtys)}
if "v2_states" not in st.session_state:
    st.session_state.v2_states = initial_states()
states = st.session_state.v2_states
point = st.selectbox("Điểm kiểm thử", list(states),
                     format_func=lambda i: f"TEST-{i+1:02d} • {qtys[i]} PC")
state = states[point]
plan, network, pc = state.plan, state.network, state.pc
status = phase_progress(plan, network, pc)
c1, c2, c3 = st.columns(3)
c1.metric("PC kế hoạch", plan.pcs)
c2.metric("Điểm mạng đã kiểm tra", network.outlets_tested)
c3.metric("PC đã lắp", pc.complete_sets_installed)
st.write("GĐ1:", status["network_status"], " • GĐ2:", status["pc_status"])
st.caption(f"Đội GĐ1: {state.network_team or 'Chưa gán'} · Đội GĐ2: {state.pc_team or 'Chưa gán'}")
mode = st.radio("Nghiệp vụ giả lập", ["ADMIN – Phân công", "KTV – Báo cáo"], horizontal=True)
phase = st.radio("Giai đoạn", [NETWORK, PC], horizontal=True,
                 format_func=lambda p: "GĐ1 – Hạ tầng mạng" if p == NETWORK else "GĐ2 – Máy tính")
if mode.startswith("ADMIN"):
    team_id = st.selectbox("Gán đội phụ trách giai đoạn", [t.team_id for t in teams.values() if phase in t.phases],
                           key=f"assign-{point}-{phase}")
    if st.button("Lưu phân công giả lập"):
        try:
            states[point] = assign(state, phase, teams[team_id], state.revision)
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
else:
    actor = st.selectbox("Đội đang báo cáo (mô phỏng tài khoản)", list(teams), key="actor")
    assigned = state.network_team if phase == NETWORK else state.pc_team
    if not assigned or actor != assigned or phase not in teams[actor].phases:
        st.info("Chỉ đội được ADMIN phân công giai đoạn này mới được báo cáo.")
    elif phase == PC and not status["network_done"]:
        st.info("Chưa đủ điều kiện: cần hoàn thành và bàn giao GĐ1.")
    elif phase == NETWORK:
        with st.form(f"network-{point}-{state.revision}"):
            st.caption(f"Kế hoạch: {plan.switches} Switch 24 cổng, {plan.pcs} điểm mạng PC, {plan.pcs*2} jack RJ45 cho hai đầu dây (chưa tính uplink/dự phòng).")
            sw = st.number_input("Switch đã lắp (lũy kế)", network.switches_installed, plan.switches, network.switches_installed)
            outlets = st.number_input("Điểm mạng đã kiểm tra đạt (lũy kế)", network.outlets_tested, plan.pcs, network.outlets_tested)
            uplink = st.checkbox("Đã kiểm tra kết nối mạng/uplink", value=network.uplink_checked, disabled=network.uplink_checked)
            handover = st.checkbox("Đã ký biên bản GĐ1 (giả lập)", value=network.handover_confirmed)
            sent = st.form_submit_button("Lưu kết quả GĐ1 giả lập", disabled=status["network_done"])
        if sent:
            try:
                states[point] = submit(state, phase, teams[actor], NetworkReport(sw, outlets, uplink, handover), uuid4().hex, state.revision)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
    else:
        with st.form(f"pc-{point}-{state.revision}"):
            installed = st.number_input("Bộ PC hoàn chỉnh đã lắp (lũy kế)", pc.complete_sets_installed, plan.pcs, pc.complete_sets_installed)
            lan = st.number_input("PC đã kiểm tra LAN đạt (lũy kế)", pc.pcs_lan_tested, plan.pcs, pc.pcs_lan_tested)
            handover = st.checkbox("Đã ký biên bản GĐ2 (giả lập)", value=pc.handover_confirmed)
            sent = st.form_submit_button("Lưu kết quả GĐ2 giả lập", disabled=status["pc_done"])
        if sent:
            try:
                states[point] = submit(state, phase, teams[actor], PCReport(installed, lan, handover), uuid4().hex, state.revision)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
st.divider()
summary = summarize((s.plan, s.network, s.pc) for s in states.values())
a,b,c,d = st.columns(4)
a.metric("Điểm giả lập", summary["sites"])
b.metric("Hoàn thành GĐ1", summary["network_done"])
c.metric("Chờ hoàn thành PC", summary["waiting_pc"])
d.metric("Hoàn thành cả hai", summary["site_done"])
st.dataframe([{"Mã điểm":s.plan.point, "PC kế hoạch":s.plan.pcs,
               "Đội GĐ1":s.network_team, "Đội GĐ2":s.pc_team,
               "GĐ1":phase_progress(s.plan,s.network,s.pc)["network_status"],
               "GĐ2":phase_progress(s.plan,s.network,s.pc)["pc_status"]}
              for s in states.values()], hide_index=True, use_container_width=True)
if st.button("Reset riêng dữ liệu giả lập trong phiên"):
    st.session_state.v2_states = initial_states()
    st.rerun()
