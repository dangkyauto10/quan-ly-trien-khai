"""Isolated V2 prototype: no Google API, no Drive, no real project data."""
import streamlit as st
from v2_phase_rules import SitePlan, NetworkReport, PCReport, phase_progress

st.set_page_config(page_title="V2 - KIỂM THỬ CÁCH LY", layout="wide")
st.title("QUẢN LÝ TRIỂN KHAI V2")
st.warning("BẢN KIỂM THỬ CÁCH LY — dữ liệu giả lập trong phiên, không đọc/ghi Google Sheets hoặc Drive. Không dùng báo cáo thật.")
st.caption("Mẫu kiểm thử nghiệp vụ hai giai đoạn, chưa thay thế các chức năng APP chính thức.")
if "v2_demo" not in st.session_state:
    st.session_state.v2_demo = {}
qtys = (2, 3, 4, 5, 6, 12, 13, 15)
point = st.selectbox("Điểm kiểm thử", list(range(len(qtys))),
                     format_func=lambda i: f"TEST-{i+1:02d} • {qtys[i]} PC")
plan = SitePlan("TEST-V2", f"TEST-{point+1:02d}", qtys[point])
network, pc = st.session_state.v2_demo.get(point, (NetworkReport(), PCReport()))
status = phase_progress(plan, network, pc)
c1, c2, c3 = st.columns(3)
c1.metric("PC kế hoạch", plan.pcs)
c2.metric("Điểm mạng đã kiểm tra", network.outlets_tested)
c3.metric("PC đã lắp", pc.complete_sets_installed)
st.write("GĐ1:", status["network_status"], " • GĐ2:", status["pc_status"])
phase = st.radio("Giai đoạn", ["GĐ1 – Hạ tầng mạng", "GĐ2 – Máy tính"], horizontal=True)
if phase.startswith("GĐ1"):
    with st.form(f"network-{point}"):
        st.caption(f"Kế hoạch: 01 Switch 24 cổng, {plan.pcs} điểm mạng PC, {plan.pcs*2} jack RJ45 cho hai đầu dây (chưa tính uplink/dự phòng).")
        team = st.selectbox("Đội giả lập", ["Đội mạng A", "Đội mạng B"])
        sw = st.number_input("Switch đã lắp", 0, plan.switches, network.switches_installed)
        outlets = st.number_input("Điểm mạng đã kiểm tra đạt", 0, plan.pcs, network.outlets_tested)
        uplink = st.checkbox("Đã kiểm tra kết nối mạng/uplink", value=network.uplink_checked)
        handover = st.checkbox("Đã ký biên bản GĐ1 (giả lập)", value=network.handover_confirmed)
        submitted = st.form_submit_button("Lưu kết quả GĐ1 giả lập", disabled=status["network_done"])
    if submitted:
        candidate = NetworkReport(sw, outlets, uplink, handover)
        try:
            phase_progress(plan, candidate, pc)
            st.session_state.v2_demo[point] = (candidate, pc)
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
else:
    if not status["network_done"]:
        st.info("Chưa đủ điều kiện: cần hoàn thành và bàn giao GĐ1.")
    else:
        with st.form(f"pc-{point}"):
            team = st.selectbox("Đội giả lập", ["Đội PC A", "Đội PC B"])
            installed = st.number_input("Bộ PC hoàn chỉnh đã lắp (gồm màn hình, chuột, bàn phím)", 0, plan.pcs, pc.complete_sets_installed)
            lan = st.number_input("PC đã kiểm tra LAN đạt", 0, plan.pcs, pc.pcs_lan_tested)
            handover = st.checkbox("Đã ký biên bản GĐ2 (giả lập)", value=pc.handover_confirmed)
            submitted = st.form_submit_button("Lưu kết quả GĐ2 giả lập", disabled=status["pc_done"])
        if submitted:
            candidate = PCReport(installed, lan, handover)
            try:
                phase_progress(plan, network, candidate)
                st.session_state.v2_demo[point] = (network, candidate)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
st.divider()
from v2_phase_rules import summarize
summary = summarize((SitePlan("TEST-V2", f"TEST-{i+1:02d}", q), *st.session_state.v2_demo.get(i, (NetworkReport(), PCReport()))) for i,q in enumerate(qtys))
a,b,c,d = st.columns(4)
a.metric("Điểm giả lập", summary["sites"])
b.metric("Hoàn thành GĐ1", summary["network_done"])
c.metric("Chờ hoàn thành PC", summary["waiting_pc"])
d.metric("Hoàn thành cả hai", summary["site_done"])
if st.button("Reset riêng dữ liệu giả lập trong phiên"):
    st.session_state.v2_demo = {}
    st.rerun()
