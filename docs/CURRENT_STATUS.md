# Autonomous Ops Platform status

Updated 29 December 2026. The CLI and package on `main` use development
version **0.43.0**. Release publication is separate from this integration.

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

Both demos use fixtures and stop at an 85% candidate with `root_cause` unset.
The second demo runs the real diagnostic agents on simulated CPU, filesystem
and network observations. The integrated snapshot passed **287 tests** on
Linux with Python 3.12.16.

## Scope and next steps

The standalone Kubernetes and Prometheus workflows already collect evidence.
Their adapters for the autonomous loop are still pending. The next checks
should connect workload identity to the correct node, bound the metrics
window and compare competing explanations using a fixed set of known cases.
Historical matches provide context. A match cannot confirm a new incident.

The loop has no route to execute shell text, restart a service, change a
network or clean up a filesystem. See the [collector contract](releases/v0.43-multi-collector-autonomous-investigation.md),
[engineering handover](PROJECT_HANDOVER.md) and [roadmap](ROADMAP.md).
