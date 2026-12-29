from __future__ import annotations

from collections.abc import Callable

from app.investigation.adapters.linux_cpu import linux_cpu_evidence
from app.investigation.autonomous_loop import EvidenceCollectionResult
from app.investigation.evidence_planner import EvidenceRequest
from app.investigation.models import InvestigationCase
from app.orchestration.linux_cpu_workflow import run_linux_cpu_workflow
from app.schemas.linux import LinuxCpuInvestigation

from ._linux_result import normalize_result, validate_host, validate_request

CpuWorkflow = Callable[..., tuple[LinuxCpuInvestigation, str | None]]


def _has_signal(result: LinuxCpuInvestigation) -> bool:
    """Require a corresponding measurement for the CPU agent's primary finding."""
    sample = result.vmstat_cpu
    busy = sample.get("us", 0) + sample.get("sy", 0)
    high_load = bool(result.load_average and result.cpu_count
                     and result.load_average[0] > result.cpu_count)

    def stalled(resource: str) -> bool:
        pressure = result.pressure.get(resource)
        return bool(pressure and pressure.some and pressure.some.avg10 >= 10)

    return {
        "cpu_saturation": busy >= 85 or stalled("cpu"),
        "d_state_blocked_tasks": high_load and result.process_states.get("D", 0) > 0,
        "io_pressure_behind_load": high_load and (sample.get("wa", 0) >= 20 or stalled("io")),
        "steal_time_pressure": sample.get("st", 0) >= 10,
        "high_load_low_cpu": high_load and bool(sample) and busy < 50,
    }.get(result.primary_diagnosis, False)


def build_linux_cpu_collector(workflow: CpuWorkflow = run_linux_cpu_workflow):
    """Register the existing read-only Linux CPU workflow for evidence collection."""

    def collect(
        request: EvidenceRequest,
        case: InvestigationCase,
    ) -> EvidenceCollectionResult:
        validate_request(request, "linux_cpu")
        investigation, _ = workflow(persist=False)
        validate_host(request, investigation)
        evidence = linux_cpu_evidence(investigation)
        for item in evidence:
            item.structured["host"] = investigation.hostname
        return normalize_result(
            request, case, investigation, evidence,
            corroborated=_has_signal(investigation),
        )

    return collect
