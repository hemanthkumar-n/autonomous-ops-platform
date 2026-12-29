"""Run three Linux collectors with offline command outputs and real diagnostic agents."""
from __future__ import annotations

import argparse

from app.agents.linux.cpu_agent import analyze_cpu_evidence
from app.agents.linux.disk_agent import analyze_disk_evidence
from app.agents.linux.network_agent import analyze_network_evidence

from .autonomous_loop import AutonomousInvestigationLoop, InvestigationLoopResult
from .collectors import (
    build_linux_cpu_collector,
    build_linux_disk_collector,
    build_linux_network_collector,
)
from .models import AffectedResource, EvidenceGap, Hypothesis, InvestigationCase

_HOST = "worker-07"
_CHECKS = (
    ("cpu", "cpu", "cpu_saturation"),
    ("disk", "disk --path /var", "filesystem_capacity_exhaustion"),
    ("network", "network --iface eth0", "no_carrier"),
)


def _case() -> InvestigationCase:
    return InvestigationCase(
        id="AOP-DEMO-MULTI-1",
        title="Node degradation with CPU, disk and network symptoms",
        source="fixture", environment="demo", severity="critical",
        symptoms=["high latency", "node pressure", "packet loss"],
        affected_resources=[AffectedResource(domain="linux", kind="host", name=_HOST)],
        evidence_gaps=[
            EvidenceGap(
                id=f"gap-{domain}", description=f"Missing {domain} evidence",
                priority="critical" if domain == "cpu" else "high",
                recommended_checks=[f"aop investigate linux {command}"], blocks_rca=True,
            )
            for domain, command, _ in _CHECKS
        ],
        hypotheses=[
            Hypothesis(
                id="multi-domain-host-pressure",
                statement="CPU contention, low disk space and a lost link may explain the degradation.",
                required_evidence_ids=[
                    f"linux.{domain}.finding.{code}" for domain, _, code in _CHECKS
                ],
                missing_evidence_ids=[f"gap-{domain}" for domain, _, _ in _CHECKS],
            )
        ],
    )


def _record(key: str, command: str, output: str) -> dict:
    return dict(key=key, label=key, command=command, output=output, status="ok", exit_code=0)


def _fixture(domain: str, persist: bool, **fields) -> dict:
    if persist is not False:
        raise ValueError("Demo collection must disable persistence")
    return dict(domain=domain, host=_HOST, platform="Linux", status="collected", **fields)


def _cpu_workflow(*, persist: bool):
    evidence = _fixture(
        "cpu", persist,
        internals={"status": "collected", "load_average": [12.0, 10.0, 8.0], "cpu_count": 4},
        results=[_record("vmstat", "vmstat 1 3", "us sy id wa st\n80 12 8 0 0")],
    )
    return analyze_cpu_evidence(evidence), None


def _disk_workflow(*, scan_path: str, persist: bool):
    if scan_path != "/var":
        raise ValueError("No fixture for the requested filesystem")
    evidence = _fixture(
        "disk", persist, path=scan_path,
        results=[
            _record("filesystem", "df -hT -- /var", "/dev/sdb1 xfs 100G 96G 4G 96% /var"),
            _record("inodes", "df -i -- /var", "/dev/sdb1 1000 400 600 40% /var"),
            _record("mount", "findmnt -T /var -o SOURCE,FSTYPE,OPTIONS,TARGET",
                    "/dev/sdb1 xfs rw,relatime /var"),
        ],
    )
    return analyze_disk_evidence(evidence), None


def _network_workflow(*, iface: str, persist: bool):
    if iface != "eth0":
        raise ValueError("No fixture for the requested interface")
    evidence = _fixture(
        "network", persist, iface=iface,
        results=[
            _record("addresses", "ip -brief address", "eth0 DOWN 192.0.2.10/24"),
            _record("routes", "ip route show table all", "default via 192.0.2.1 dev eth0"),
            _record("resolvers", "cat /etc/resolv.conf", "nameserver 192.0.2.2"),
        ],
        nic={
            "host": _HOST, "iface": iface, "interfaces": [iface],
            "results": [_record("eth0.carrier", "cat /sys/class/net/eth0/carrier", "0")],
        },
    )
    return analyze_network_evidence(evidence), None


def run_demo() -> InvestigationLoopResult:
    return AutonomousInvestigationLoop(
        collectors={
            "linux_cpu": build_linux_cpu_collector(_cpu_workflow),
            "linux_disk": build_linux_disk_collector(_disk_workflow),
            "linux_network": build_linux_network_collector(_network_workflow),
        }
    ).run(_case())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("summary", "json"), default="summary")
    args = parser.parse_args()
    result = run_demo()
    if args.format == "json":
        print(result.model_dump_json(indent=2))
        return

    print("AOP autonomous investigation v0.43 - multi collector")
    print(f"case: {result.case.id}")
    print(f"stop_reason: {result.stop_reason}")
    print(f"requests_executed: {result.total_requests_executed}")
    print(f"evidence_added: {result.total_evidence_added}")
    print(f"remaining_gaps: {len(result.case.evidence_gaps)}")
    for step in result.steps:
        print(f"step {step.number}: {', '.join(step.executed_request_ids)} -> {step.decision_state} ({step.confidence:.0%})")
    if result.case.rca_candidate:
        print(f"rca_candidate: {result.case.rca_candidate.statement}")
        print(f"confidence: {result.case.rca_candidate.confidence:.0%}")
        for reason in result.case.rca_candidate.why:
            print(f"  + {reason}")
    print(f"confirmed_root_cause: {result.case.root_cause or 'none'}")
    print("safety: offline Linux fixtures, persistence disabled, no remediation")


if __name__ == "__main__":
    main()
