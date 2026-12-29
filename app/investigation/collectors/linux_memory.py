from __future__ import annotations

from collections.abc import Callable

from app.investigation.adapters.linux_memory import linux_memory_to_case
from app.investigation.autonomous_loop import EvidenceCollectionResult
from app.investigation.evidence_planner import EvidenceRequest
from app.investigation.models import InvestigationCase
from app.orchestration.linux_memory_workflow import run_linux_memory_workflow
from app.schemas.linux import LinuxMemoryInvestigation

from ._linux_result import normalize_result, validate_host, validate_request

MemoryWorkflow = Callable[..., tuple[LinuxMemoryInvestigation, str | None]]


def _has_signal(result: LinuxMemoryInvestigation) -> bool:
    diagnosis = result.primary_diagnosis
    if diagnosis == "kernel_oom_kill":
        return bool(result.oom_events)
    if diagnosis == "low_available_memory":
        return result.mem_available_percent is not None and 0 <= result.mem_available_percent <= 10
    if diagnosis == "active_swap_pressure":
        return max(result.swap_in_per_second or 0, result.swap_out_per_second or 0) > 0
    keys = {
        "cgroup_memory_oom": ("event_oom", "event_oom_kill"),
        "cgroup_memory_high": ("event_high",),
    }
    for key in keys.get(diagnosis, ()):
        value = str(result.cgroup_memory.get(key, ""))
        if value.isdecimal() and int(value) > 0:
            return True
    return False


def build_linux_memory_collector(
    workflow: MemoryWorkflow = run_linux_memory_workflow,
):
    """Return a registered read-only collector backed by AOP's Linux memory workflow."""

    def collect(
        request: EvidenceRequest,
        case: InvestigationCase,
    ) -> EvidenceCollectionResult:
        validate_request(request, "linux_memory")
        pid_value = request.metadata.get("pid")
        if pid_value is not None and (not pid_value.isdecimal() or int(pid_value) <= 0):
            raise ValueError("Expected a positive PID")
        pid = int(pid_value) if pid_value else None
        investigation, _ = workflow(pid=pid, persist=False)
        validate_host(request, investigation)
        if investigation.pid != pid or investigation.raw_evidence.get("pid", pid) != pid:
            raise ValueError("Memory evidence came from a different process")
        normalized = linux_memory_to_case(
            investigation,
            case_id=f"{case.id}-linux-memory",
            environment=case.environment,
        )
        for item in normalized.evidence:
            item.structured["host"] = investigation.hostname
            if pid is not None:
                item.structured["requested_pid"] = pid
        return normalize_result(
            request, case, investigation, normalized.evidence,
            corroborated=_has_signal(investigation),
        )

    return collect
