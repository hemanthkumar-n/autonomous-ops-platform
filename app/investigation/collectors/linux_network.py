from __future__ import annotations

from collections.abc import Callable

from app.investigation.autonomous_loop import EvidenceCollectionResult, EvidenceCollector
from app.investigation.evidence_planner import EvidenceRequest
from app.investigation.linux_scope import validate_iface
from app.investigation.models import InvestigationCase
from app.orchestration.linux_network_workflow import run_linux_network_workflow
from app.schemas.linux import LinuxNetworkInvestigation

from ._linux_result import (
    derived_findings, measurement, normalize_result, observations, validate_host, validate_request,
)

NetworkWorkflow = Callable[..., tuple[LinuxNetworkInvestigation, str | None]]


def build_linux_network_collector(
    workflow: NetworkWorkflow = run_linux_network_workflow,
) -> EvidenceCollector:
    """Separate host-wide route and DNS signals from interface observations."""
    def collect(request: EvidenceRequest, case: InvestigationCase) -> EvidenceCollectionResult:
        validate_request(request, "linux_network")
        targets = {request.metadata[k] for k in ("iface", "interface") if k in request.metadata}
        if len(targets) > 1:
            raise ValueError("Conflicting network interfaces")
        iface = validate_iface(targets.pop()) if targets else None
        result, _ = workflow(iface=iface, persist=False)
        validate_host(request, result)
        raw = result.raw_evidence
        nic = raw.get("nic") or {}
        if nic.get("host", result.hostname) != result.hostname:
            raise ValueError("NIC evidence came from a different host")
        if (result.iface != iface or raw.get("iface", iface) != iface
                or nic.get("iface", iface) != iface
                or (iface and nic.get("interfaces", [iface]) != [iface])):
            raise ValueError("Network evidence came from a different interface")

        host = {"host": result.hostname, "scope": "host"}
        records = observations(raw)
        items = []
        supported = set()
        for key, command in (("routes", "ip route show table all"), ("resolvers", "cat /etc/resolv.conf")):
            record = records.get(key)
            if not record or record["command"] != command or "output" not in record:
                continue
            lines = [s.strip() for s in record["output"].splitlines() if s.strip()]
            if key == "resolvers":
                lines = [s for s in lines if s.startswith("nameserver")]
                if lines != result.resolvers:
                    continue
                if not iface and not lines:
                    supported.add("missing_dns_resolver")
            else:
                if lines != result.routes:
                    continue
                if not iface and lines and not any(s.split()[0] in {"default", "0.0.0.0/0", "::/0"} for s in lines):
                    supported.add("missing_default_route")
            items.append(measurement("network", key, command, host, {key: lines}))

        if iface:
            scope = {"host": result.hostname, "interface": iface}
            signals = observations(nic)
            for signal in ("operstate", "carrier", "speed", "duplex"):
                record = signals.get(f"{iface}.{signal}")
                if not record or record["command"] != f"cat /sys/class/net/{iface}/{signal}":
                    continue
                value = record.get("output", "").strip()
                if not value or value != result.nic_signals.get(signal):
                    continue
                items.append(measurement("network", signal, record["command"], scope, {signal: value}))
                if signal == "carrier" and value == "0":
                    supported.add("no_carrier")
                if signal == "operstate" and value in {"down", "notpresent"}:
                    supported.add("interface_down")

        items.extend(derived_findings(result, "network", {
            "host": result.hostname, "requested_interface": iface,
        }))
        return normalize_result(
            request, case, result, items,
            corroborated=result.primary_diagnosis in supported,
        )

    return collect
