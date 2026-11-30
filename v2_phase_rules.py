"""V2 phase completion rules. Pure functions; no external reads or writes.

The expected PC count must come from an approved plan, not from currently
allocated or received stock. One network outlet per PC. Logistics are
deliberately separate from technical acceptance.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class SitePlan:
    project: str
    point: str
    pcs: int
    switches: int = 1

    def __post_init__(self):
        if not self.project.strip() or not self.point.strip():
            raise ValueError("Thiếu mã dự án/điểm.")
        if type(self.pcs) is not int or self.pcs <= 0:
            raise ValueError("Số PC kế hoạch phải là số nguyên dương.")
        if type(self.switches) is not int or self.switches <= 0:
            raise ValueError("Số Switch kế hoạch phải là số nguyên dương.")
        # Reserve at least one port per switch for uplink.
        if self.pcs > self.switches * 23:
            raise ValueError("Không đủ cổng Switch theo kế hoạch.")

@dataclass(frozen=True)
class NetworkReport:
    switches_installed: int = 0
    outlets_tested: int = 0
    uplink_checked: bool = False
    handover_confirmed: bool = False

@dataclass(frozen=True)
class PCReport:
    complete_sets_installed: int = 0
    pcs_lan_tested: int = 0
    handover_confirmed: bool = False

def _bounded(value, limit, label):
    if type(value) is not int or not 0 <= value <= limit:
        raise ValueError(label + " vượt kế hoạch hoặc không hợp lệ.")

def phase_progress(plan, network=NetworkReport(), pc=PCReport()):
    """One point, one approved plan. No inference from shipment or SKU count."""
    _bounded(network.switches_installed, plan.switches, "Switch")
    _bounded(network.outlets_tested, plan.pcs, "Điểm mạng")
    _bounded(pc.complete_sets_installed, plan.pcs, "Bộ PC")
    _bounded(pc.pcs_lan_tested, pc.complete_sets_installed, "PC kiểm tra LAN")
    n_ready = (network.switches_installed == plan.switches
               and network.outlets_tested == plan.pcs
               and network.uplink_checked)
    if network.handover_confirmed and not n_ready:
        raise ValueError("GĐ1 chưa đủ điều kiện bàn giao.")
    n_done = n_ready and network.handover_confirmed
    if (pc.complete_sets_installed or pc.pcs_lan_tested or pc.handover_confirmed) and not n_done:
        raise ValueError("Chưa bàn giao GĐ1, không được ghi kết quả GĐ2.")
    p_ready = (pc.complete_sets_installed == plan.pcs
               and pc.pcs_lan_tested == plan.pcs)
    if pc.handover_confirmed and not p_ready:
        raise ValueError("GĐ2 chưa đủ điều kiện bàn giao.")
    p_done = n_done and p_ready and pc.handover_confirmed
    n_started = bool(network.switches_installed or network.outlets_tested or network.uplink_checked)
    p_started = bool(pc.complete_sets_installed or pc.pcs_lan_tested)
    return {
        "network_done": n_done, "pc_done": p_done, "site_done": n_done and p_done,
        "network_status": "Hoàn thành" if n_done else "Đang thực hiện" if n_started else "Chưa thực hiện",
        "pc_status": "Hoàn thành" if p_done else "Đang thực hiện" if p_started else "Chờ lắp PC" if n_done else "Chờ GĐ1",
        "planned_outlets": plan.pcs, "tested_outlets": network.outlets_tested,
        "planned_pcs": plan.pcs, "installed_pcs": pc.complete_sets_installed,
    }

def summarize(snapshots):
    """Aggregate unique (project, point) snapshots, never report events."""
    seen = set()
    result = dict(sites=0, network_done=0, pc_done=0, site_done=0,
                  waiting_pc=0, planned_outlets=0, tested_outlets=0,
                  planned_pcs=0, installed_pcs=0)
    for plan, network, pc in snapshots:
        key = (plan.project, plan.point)
        if key in seen:
            raise ValueError("Trùng mã dự án/điểm trong thống kê.")
        seen.add(key)
        status = phase_progress(plan, network, pc)
        result["sites"] += 1
        for k in ("network_done", "pc_done", "site_done", "planned_outlets",
                  "tested_outlets", "planned_pcs", "installed_pcs"):
            result[k] += status[k]
        result["waiting_pc"] += status["network_done"] and not status["pc_done"]
    return result
