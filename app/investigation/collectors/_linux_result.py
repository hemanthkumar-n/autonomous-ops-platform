"""Shared evidence checks for registered read-only Linux collectors."""
from __future__ import annotations

from typing import Any

from app.investigation.autonomous_loop import EvidenceCollectionResult
from app.investigation.evidence_planner import EvidenceRequest
from app.investigation.models import InvestigationCase
from app.schemas.evidence import EvidenceItem
from app.schemas.linux import (
    LinuxCpuInvestigation,
    LinuxDiskInvestigation,
    LinuxMemoryInvestigation,
    LinuxNetworkInvestigation,
)

Investigation = (
    LinuxCpuInvestigation | LinuxDiskInvestigation
    | LinuxMemoryInvestigation | LinuxNetworkInvestigation
)
MIN_CONFIDENCE = 80

# Keep the multi-collector summary for display. Only an observed primary
# finding can support a hypothesis, never the summary or its confidence.
_SUMMARY_FIELDS = {
    "linux_cpu": {
        "load_average", "cpu_count", "running_tasks", "total_tasks", "process_states", "vmstat_cpu",
    },
    "linux_disk": {
        "path", "filesystem_use_percent", "inode_use_percent", "mount_source",
        "filesystem_type", "mount_point", "io_sample",
    },
    "linux_network": {"iface", "interfaces", "routes", "resolvers", "nic_signals"},
}


def validate_request(request: EvidenceRequest, kind: str) -> None:
    if not request.read_only or request.collector != kind:
        raise ValueError(f"Invalid read-only {kind} request")
    targets = {request.metadata[k] for k in ("host", "node") if k in request.metadata}
    if len(targets) > 1 or "" in targets:
        raise ValueError("Conflicting or empty host target")


def validate_host(request: EvidenceRequest, investigation: Investigation) -> None:
    host = investigation.hostname
    expected = request.metadata.get("host") or request.metadata.get("node")
    if not host or host == "unknown" or (expected and expected != host):
        raise ValueError("Linux evidence came from a different or unknown host")
    if investigation.raw_evidence.get("host", host) != host:
        raise ValueError("Raw evidence hostname does not match investigation")


def observations(payload: dict) -> dict[str, dict]:
    """Keep only unambiguous, successful command records."""
    seen = set()
    results = {}
    for record in payload.get("results", []):
        if not isinstance(record, dict):
            continue
        key = record.get("key")
        if not isinstance(key, str):
            continue
        if key in seen:
            results.pop(key, None)
            continue
        seen.add(key)
        command = record.get("command")
        if (record.get("status") == "ok" and record.get("exit_code") in (None, 0)
                and isinstance(command, str) and command.strip()):
            results[key] = record
    return results


def measurement(
    domain: str, name: str, command: str, scope: dict[str, Any], values: dict[str, Any]
) -> EvidenceItem:
    return EvidenceItem(
        id=f"linux.{domain}.{name}", domain="linux", source=f"aop-linux-{domain}",
        title=f"Linux {domain} {name}", summary=f"Observed {domain} {name} evidence.",
        command=command, structured={**values, **scope}, tags=[domain, "measurement"],
    )


def derived_findings(
    investigation: LinuxDiskInvestigation | LinuxNetworkInvestigation,
    domain: str,
    scope: dict[str, Any],
) -> list[EvidenceItem]:
    return [
        EvidenceItem(
            id=f"linux.{domain}.finding.{finding.code}", domain="linux",
            source=f"aop-linux-{domain}", title=finding.code, summary=finding.summary,
            severity=finding.severity if finding.severity in {"info", "warning", "critical"} else "info",
            raw="\n".join(finding.evidence) or None,
            structured={**scope, "source_confidence": finding.confidence,
                        "next": finding.next, "next_explanation": finding.next_explanation,
                        "derived": True},
            tags=[domain, "finding", finding.code],
        )
        for finding in investigation.findings
    ]


def normalize_result(
    request: EvidenceRequest,
    case: InvestigationCase,
    investigation: Investigation,
    evidence: list[EvidenceItem],
    *,
    corroborated: bool,
) -> EvidenceCollectionResult:
    """Only the requested, observed primary finding can close an open gap."""
    if fields := _SUMMARY_FIELDS.get(request.collector):
        domain = request.collector.removeprefix("linux_")
        evidence.append(EvidenceItem(
            id=f"linux.{domain}.summary", domain="linux", source=f"aop-linux-{domain}",
            title=f"Linux {domain} investigation", summary=investigation.summary,
            structured={
                "hostname": investigation.hostname,
                "primary_diagnosis": investigation.primary_diagnosis,
                "source_confidence": investigation.confidence,
                "evidence_gaps": investigation.evidence_gaps,
                "derived": True,
                **investigation.model_dump(include=fields),
            },
            tags=["linux", domain, "summary"],
        ))
    existing = case.evidence_by_id()
    seen = set()
    for item in evidence:
        previous = existing.get(item.id)
        if item.id in seen or (previous and previous.model_dump(exclude={"timestamp"})
                              != item.model_dump(exclude={"timestamp"})):
            raise ValueError(f"Evidence ID collision: {item.id}")
        seen.add(item.id)

    diagnosis = investigation.primary_diagnosis
    primary = next(
        (item for item in evidence if "finding" in item.tags and item.title == diagnosis),
        None,
    )
    gap = request.gap_id
    supporting = {}
    reasons = {}
    if (
        corroborated
        and gap and any(g.id == gap for g in case.evidence_gaps)
        and investigation.status == "diagnosed"
        and diagnosis not in {"insufficient_evidence", "unsupported_platform"}
        and investigation.confidence >= MIN_CONFIDENCE
        and primary is not None
        and primary.structured.get("source_confidence", 0) >= MIN_CONFIDENCE
    ):
        for hypothesis in case.hypotheses:
            if (gap in hypothesis.missing_evidence_ids
                    and primary.id in hypothesis.required_evidence_ids
                    and request.metadata.get("hypothesis_id", hypothesis.id) == hypothesis.id):
                supporting[hypothesis.id] = [primary.id]
                reasons[hypothesis.id] = [primary.summary]

    notes = [
        f"{request.collector}_primary_diagnosis={diagnosis}",
        f"{request.collector}_source_confidence={investigation.confidence}",
        *investigation.evidence_gaps,
    ]
    if not supporting:
        notes.append("No matching open gap with sufficient supporting evidence.")
    return EvidenceCollectionResult(
        request_id=request.id,
        evidence=evidence,
        supporting_evidence=supporting,
        supporting_reasons=reasons,
        resolved_gap_ids=[gap] if gap and supporting else [],
        notes=notes,
    )
