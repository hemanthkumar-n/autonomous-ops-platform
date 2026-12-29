# Autonomous Ops Platform status

Updated 29 December 2026. The CLI and package on `main` use development
version **0.43.0**. Release publication is separate from this integration.

[Run the demo](../README.md#quick-start) · [Understand its decision](INVESTIGATION_LOOP.md) · [Set up a lab](setup/installation.md) · [Next milestones](ROADMAP.md#remaining-v043-work)

## Integration record

All seven remote branch tips were ancestors of [the integrated snapshot](https://github.com/hemanthkumar-n/autonomous-ops-platform/commit/63fa2326e06fd16a061f0a647cfff95be3e5732a)
on 29 December 2026. Two were already present in `main`. The other five
were integrated in two reviewed merges. The source branches were retained.

| Merged work | What the integration kept |
|---|---|
| [PR #2](https://github.com/hemanthkumar-n/autonomous-ops-platform/pull/2) · [9afc729](https://github.com/hemanthkumar-n/autonomous-ops-platform/commit/9afc7295ee1c8f6d5d88cc5cf1a7ff809688edc9) | Loop prototypes, planner policy, request budgets, audit checks and expanded dry-run output |
| [PR #3](https://github.com/hemanthkumar-n/autonomous-ops-platform/pull/3) · [63fa232](https://github.com/hemanthkumar-n/autonomous-ops-platform/commit/63fa2326e06fd16a061f0a647cfff95be3e5732a) | Multi-collector demo and summaries, scoped Linux evidence checks, matching CLI and package versions, and clean JSON on stdout |

## What works

The v0.42 investigation loop prioritizes blocking gaps, carries resource
identity into requests and counts failed attempts against its budget.
The v0.43 Linux registry lets one case use several read-only collectors.
Callers opt in by passing `build_default_linux_collectors()` to
`AutonomousInvestigationLoop`.

| Collector | Target | Example evidence |
|---|---|---|
| `linux_memory` | Host or PID | OOM events, swap pressure, cgroup counters |
| `linux_cpu` | Host | CPU time, scheduler state, pressure |
| `linux_disk` | Explicit path | Capacity, inode usage, mount options |
| `linux_network` | Interface or host | Carrier state, routing table, resolvers |

The planner chooses registered collectors from the case's evidence gaps.
Each collector calls its existing local workflow with persistence disabled.
A host name checks where evidence came from. It does not enable remote
execution. The loop records evidence and reasons, re-evaluates confidence
and stops at a candidate or a safety limit. Only a subsequent validation
step can confirm a root cause.

## Reproduce the offline checks

From the repository root with the project dependencies installed, run

```bash
python -m app.investigation.demo_autonomous_loop --format json
python -m app.investigation.demo_multi_collector_loop --format json
python -m unittest discover -s tests -v
```

The figures below come from the integrated snapshot on Linux with Python
3.12.16. It passed **287 offline tests**. HTTPX needed its optional SOCKS
transport in the proxy-enabled test environment. The
[installation guide](setup/installation.md#troubleshooting) covers that case.

| Offline case | Requests executed | Evidence items | Open gaps | Score | Confirmed root cause |
|---|---:|---:|---:|---:|---|
| Memory pressure after a pod restart | 1 | 1 | 0 | 85% | `null` |
| CPU, filesystem and network symptoms | 3 | 15 | 0 | 85% | `null` |

Both returned `rca_candidate`. The second demo ran the diagnostic agents on
fixture inputs. Live cluster, metrics, provider and remote-node behavior
were outside this verification.

## Scope and next steps

The standalone Kubernetes and Prometheus workflows already collect evidence.
Their adapters for the autonomous loop are still pending. The next checks
should connect workload identity to the correct node, bound the metrics
window and compare competing explanations using a fixed set of known cases.
Historical matches provide context. A match cannot confirm a new incident.

The loop has no route to execute shell text, restart a service, change a
network or clean up a filesystem. See the [collector contract](releases/v0.43-multi-collector-autonomous-investigation.md),
[engineering handover](PROJECT_HANDOVER.md) and [roadmap](ROADMAP.md).
