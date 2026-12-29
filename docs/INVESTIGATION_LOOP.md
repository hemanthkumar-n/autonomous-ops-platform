# Investigating an incident with the Linux collectors

A service on `worker-07` is slow. CPU demand is high, the filesystem containing
`/var` is nearly full and one network interface has lost its carrier. Which
observations support the incident hypothesis, and which only describe the host?

The [offline demo](../app/investigation/demo_multi_collector_loop.py) runs this
case with fixed command outputs. It uses the same diagnostic agents and
collector checks as the local Linux workflows. It runs no host commands,
queries no external services and writes no incident records.

## Run the case

Complete the [Python setup](setup/installation.md#install-aop) and run these
commands from the repository root in the activated environment.

```bash
python -m app.investigation.demo_multi_collector_loop
python -m app.investigation.demo_multi_collector_loop --format json | python -m json.tool
```

The summary should show three executed requests, 15 evidence items, zero
remaining gaps and an 85% candidate. The JSON contains the full case. The
three IDs in `case.rca_candidate.supporting_evidence_ids` explain why the
loop stopped.

| Signal in the fixture | Required finding | Why it counts |
|---|---|---|
| 80% user time plus 12% system time | `linux.cpu.finding.cpu_saturation` | The sample shows 92% busy time. Load average alone cannot distinguish CPU contention from blocked I/O. |
| `df -hT -- /var` reports 96% used | `linux.disk.finding.filesystem_capacity_exhaustion` | The requested path, successful command and parsed percentage agree. |
| `eth0` carrier reads `0` | `linux.network.finding.no_carrier` | The interface, recorded command, raw value and normalized signal agree. |

The other 12 items include observations, summaries and secondary findings.
For example, missing link-speed data appears in the case but adds no support
for a lost carrier. Review `case.rca_candidate.why` alongside the supporting
IDs. An operator still needs to establish whether the service actually uses
that interface or writes to the affected filesystem.

## How the loop decides

```mermaid
flowchart TD
    A["Evaluate the case"] --> B{"Blocking gaps cleared and score sufficient?"}
    B -->|Yes| C["Record an RCA candidate"]
    B -->|No| D["Plan checks for open gaps"]
    D --> E{"Registered check and budget available?"}
    E -->|No| F["Stop and report remaining gaps"]
    E -->|Yes| G["Collect read-only evidence"]
    G --> H{"Result matches the request ID?"}
    H -->|No| I["Reject the result and stop"]
    H -->|Yes| J["Add evidence and resolve supported gaps"]
    J --> A
```

The diagram shows the normal collection path. Exceptions and partial results
are covered under [stop reasons](#stop-reasons).

**Source confidence** belongs to an individual workflow. The
[Linux result handler](../app/investigation/collectors/_linux_result.py)
requires a diagnosed result, a corroborating measurement and at least 80 out
of 100 for both the workflow and its primary finding. The hypothesis must
require the finding ID and list the open gap in `missing_evidence_ids`.
A summary by itself cannot close a gap.

**Case confidence** is a deterministic score. In this fixture the hypothesis
has three supporting findings, no contradictions, all three required IDs
covered and no blocking gaps. The [default policy](../app/investigation/confidence.py)
awards 0.55 for full support and 0.30 for full coverage. That yields 0.85,
above the 0.80 candidate threshold. Treat this as a policy score. It does
not estimate the statistical probability of a cause. Any remaining blocking
gap prevents a candidate.

The result keeps `case.rca_candidate.validation_state` at `candidate` and
`case.root_cause` at `null`. The loop performs no remediation.

## Preview a plan without collecting data

Run this self-contained example in Python. It builds a single hypothesis
and prints the proposed request without registering or invoking a collector.

```python
from app.investigation import (
    AffectedResource,
    EvidenceGap,
    EvidencePlanner,
    Hypothesis,
    InvestigationCase,
)

case = InvestigationCase(
    id="preview-1",
    title="Writes under /var are failing",
    source="offline-preview",
    affected_resources=[
        AffectedResource(domain="linux", kind="host", name="worker-07")
    ],
    evidence_gaps=[
        EvidenceGap(
            id="gap-space",
            description="Check available space on the affected filesystem",
            recommended_checks=["aop investigate linux disk --path /var"],
            blocks_rca=True,
        )
    ],
    hypotheses=[
        Hypothesis(
            id="capacity",
            statement="The filesystem containing /var is full.",
            required_evidence_ids=[
                "linux.disk.finding.filesystem_capacity_exhaustion"
            ],
            missing_evidence_ids=["gap-space"],
        )
    ],
)

request = EvidencePlanner().plan(case).requests[0]
assert request.collector == "linux_disk"
assert request.read_only
assert request.metadata == {"host": "worker-07", "path": "/var"}
print(request.model_dump_json(indent=2))
```

To see how a missing target is handled, continue in the same Python session.
With no path or filesystem resource, the planner requests manual review
and leaves `/` untouched.

```python
case.evidence_gaps[0].recommended_checks = ["aop investigate linux disk"]
request = EvidencePlanner().plan(case).requests[0]
assert request.collector == "manual_review"
print(request.metadata["review_reason"])
```

## Select a collection mode

| Goal | Entry point | What runs |
|---|---|---|
| Reproduce the one-request memory example | `python -m app.investigation.demo_autonomous_loop` | A synthetic collector for a pod restart case |
| Reproduce the three-request example | `python -m app.investigation.demo_multi_collector_loop` | Linux agents and collectors with fixture inputs |
| Inspect one local Linux filesystem | `aop investigate linux disk --path /var --no-persist` | The standalone disk workflow with incident storage disabled |
| Run a case from Python | `AutonomousInvestigationLoop(collectors=build_default_linux_collectors()).run(case)` | Explicitly registered local Linux workflows with `persist=False` |

Import `AutonomousInvestigationLoop` from `app.investigation` and
`build_default_linux_collectors` from `app.investigation.collectors`.
Calling `.run(case)` updates that case in place. Live collectors run on the
machine hosting AOP. Supplying a hostname checks the returned identity and
does not start an SSH session. Use fixtures for a host you cannot access.

### Target selection

| Collector | Scope accepted by the planner | Common reason to stop |
|---|---|---|
| `linux_memory` | One host, optionally one positive PID | The requested PID conflicts with a process resource. |
| `linux_cpu` | One host, no extra selectors | The case names different hosts or nodes. |
| `linux_disk` | One absolute path from `--path` or a unique filesystem resource | The path is missing, contains parent traversal or conflicts with another target. |
| `linux_network` | One `--iface` or a unique interface resource. A host-wide network check can inspect routes and DNS. | A host-wide result cannot establish a specific NIC failure. |

Keep different hosts, filesystems or NICs in separate cases. The current
evidence IDs are shared across targets. A different observation under an
existing ID is rejected. The [regression notes](releases/v0.43-disk-network-review.md)
list the evidence checks by domain.

## Stop reasons

The default planner selects up to four requests per step. The loop allows
five steps and twelve attempted collector calls in total. A failed call
consumes an attempt. A skipped, unregistered collector does not.

| `stop_reason` | What to inspect next |
|---|---|
| `rca_candidate` | Review supporting IDs, contradictions, `why` and `why_not`. Validate the proposed cause against independent evidence. |
| `no_registered_safe_collector` | Inspect skipped requests and `case.audit_timeline`. Check registration, targets and collector errors. |
| `request_budget_exhausted` or `step_budget_exhausted` | Compare attempted and executed counts. Prioritize unresolved blocking gaps before another run. |
| `collector_error` | With `stop_on_collector_error=True`, the loop stops on the first exception. Otherwise it audits the failure and can continue. |
| `collector_contract_error` | The returned request ID did not match. The loop rejected the evidence. Check the collector implementation. |
| `no_additional_evidence_plan` or `escalate_no_safe_plan` | No eligible check remains. Review the missing evidence and choose the next check manually. |

Inspect `steps[].plan.requests` for the planned target, `case.evidence` for
observations and `case.audit_timeline` for skipped or rejected work.
For implementation details see the [planner](../app/investigation/evidence_planner.py),
[loop](../app/investigation/autonomous_loop.py) and
[offline tests](../tests/test_v043_linux_loop.py).
