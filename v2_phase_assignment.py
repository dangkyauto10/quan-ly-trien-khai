"""Phase-scoped assignments and cumulative reports. Pure isolated V2 model."""
from dataclasses import dataclass, replace, field
from v2_phase_rules import SitePlan, NetworkReport, PCReport, phase_progress

NETWORK, PC = "GD1", "GD2"

@dataclass(frozen=True)
class Team:
    project: str
    team_id: str
    phases: frozenset
    active: bool = True

@dataclass(frozen=True)
class SiteState:
    plan: SitePlan
    network_team: str = ""
    pc_team: str = ""
    network: NetworkReport = field(default_factory=NetworkReport)
    pc: PCReport = field(default_factory=PCReport)
    revision: int = 0
    report_ids: frozenset = field(default_factory=frozenset)

def _validate_team(state, phase, team):
    if phase not in (NETWORK, PC):
        raise ValueError("Giai đoạn không hợp lệ.")
    if (not team.active or not team.team_id.strip()
            or team.project != state.plan.project or phase not in team.phases):
        raise ValueError("Đội không đủ quyền thực hiện giai đoạn/dự án.")

def assign(state, phase, team, expected_revision):
    if state.revision != expected_revision:
        raise ValueError("Dữ liệu đã thay đổi, cần cập nhật.")
    _validate_team(state, phase, team)
    if phase == NETWORK:
        if state.network != NetworkReport() and state.network_team != team.team_id:
            raise ValueError("GĐ1 đã phát sinh kết quả; cần đối soát trước khi đổi đội.")
        return replace(state, network_team=team.team_id, revision=state.revision+1)
    if state.pc != PCReport() and state.pc_team != team.team_id:
        raise ValueError("GĐ2 đã phát sinh kết quả; cần đối soát trước khi đổi đội.")
    return replace(state, pc_team=team.team_id, revision=state.revision+1)

def submit(state, phase, team, report, report_id, expected_revision):
    _validate_team(state, phase, team)
    if not isinstance(report_id, str) or not report_id.strip() or report_id in state.report_ids:
        raise ValueError("Mã báo cáo rỗng hoặc đã được ghi.")
    if expected_revision != state.revision:
        raise ValueError("Dữ liệu đã thay đổi, cần cập nhật.")
    if (state.network_team if phase == NETWORK else state.pc_team) != team.team_id:
        raise ValueError("Đội không được phân công giai đoạn tại điểm này.")
    status = phase_progress(state.plan, state.network, state.pc)
    if phase == NETWORK:
        if not isinstance(report, NetworkReport) or status["network_done"]:
            raise ValueError("GĐ1 đã khóa hoặc sai loại báo cáo.")
        old = state.network
        if (report.switches_installed < old.switches_installed
                or report.outlets_tested < old.outlets_tested
                or (old.uplink_checked and not report.uplink_checked)):
            raise ValueError("Không được giảm số lũy kế; cần ADMIN đối soát.")
        if report == old:
            raise ValueError("Báo cáo không có thay đổi.")
        phase_progress(state.plan, report, state.pc)
        changes = {"network": report}
    else:
        if not isinstance(report, PCReport) or status["pc_done"]:
            raise ValueError("GĐ2 đã khóa hoặc sai loại báo cáo.")
        if not status["network_done"]:
            raise ValueError("Chưa bàn giao GĐ1.")
        old = state.pc
        if (report.complete_sets_installed < old.complete_sets_installed
                or report.pcs_lan_tested < old.pcs_lan_tested):
            raise ValueError("Không được giảm số lũy kế; cần ADMIN đối soát.")
        if report == old:
            raise ValueError("Báo cáo không có thay đổi.")
        phase_progress(state.plan, state.network, report)
        changes = {"pc": report}
    return replace(state, **changes, revision=state.revision+1,
                   report_ids=state.report_ids | {report_id})
