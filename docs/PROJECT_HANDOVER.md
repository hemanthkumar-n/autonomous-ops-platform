# Autonomous Ops Platform: Project Handover

Updated 29 December 2026

## Start Here

Start with [current status](CURRENT_STATUS.md) for the verified GitHub
snapshot, then use the links below for the task at hand. Current source and
tests determine implemented behavior.

| Task | Read first |
|---|---|
| Install and run an offline case | [Installation](setup/installation.md) and [investigation guide](INVESTIGATION_LOOP.md) |
| Understand a prior change | [Release notes](releases/README.md) and [project memory](AUTONOMOUS_OPS_PLATFORM_MEMORY_LANE.md) |
| Extend a collector | [Planner](../app/investigation/evidence_planner.py), [loop](../app/investigation/autonomous_loop.py) and [scope tests](../tests/test_v043_linux_loop.py) |
| Work on Kubernetes or Linux troubleshooting | [Kubernetes CLI](KUBERNETES_CLI.md), [Linux CLI](LINUX_CLI.md) and [Linux investigation order](linux/LINUX_INVESTIGATION_LADDER.md) |
| Extend Linux diagnostics | [Command catalog](../app/memory/knowledgebase/linux_troubleshooting_command_catalog.md) and [Linux operations](../app/tools/linux/operations.py) |
| Change alerts, metrics or providers | [Observability strategy](architecture/observability-dashboard-strategy.md) |
| Change retrieval or recurrence | [External knowledge](architecture/external-knowledge-ingestion.md) and [incident patterns](roadmap/incident-pattern-intelligence.md) |
| Plan product work | [Roadmap](ROADMAP.md), [product vision](AOP_PRODUCT_VISION.md) and [enterprise platform](architecture/enterprise-platform-evolution.md) |

## v0.43 Linux collector integration

The [three-collector demo](releases/v0.43-multi-collector-autonomous-investigation.md)
checks CPU busy time, space on `/var` and the carrier on `eth0`. It runs offline
and produces a candidate supported by three specific findings. The
[regression record](releases/v0.43-disk-network-review.md) explains why a
different path, interface or diagnosis cannot close the requested gap.

## Verified Baseline

```text
Development version: 0.43.0
Branch: main
Remote: origin/main
Offline tests: 287 passing
CLI entry point: aop
Python: 3.11+
```

Verification:

```bash
source venv/bin/activate
aop --version
python -m app.investigation.demo_autonomous_loop --format json
python -m app.investigation.demo_multi_collector_loop --format json
python -m unittest discover -s tests -q
git diff --check
git status --short --branch
```

Expected version:

```text
aop, version 0.43.0
```

## What AOP Is

AOP is intended to become one operational source of truth for SRE teams:

```text
Linux + Kubernetes + AWS + observability + runbooks + incident history
  -> normalized evidence
  -> deterministic findings
  -> operational memory
  -> AI-assisted reasoning
  -> human-approved safe action
  -> validation and learning
```

The founder's Linux administration experience is part of the product's core
knowledge. AOP must learn troubleshooting order and interpretation, not merely
execute a large list of commands.

## What Is Implemented

### Investigation loop

- `EvidencePlanner` prioritizes blocking gaps and carries target identity.
- `AutonomousInvestigationLoop` accepts explicitly registered read-only collectors.
- `build_default_linux_collectors()` registers memory, CPU, disk and network workflows. Each disables incident persistence during collection.
- The default limits are four requests per step, five steps and twelve total attempts. Failed attempts consume the budget.
- Linux findings need matching scope, corroboration and an explicit relationship to the requested hypothesis and gap.
- The case retains a separate `rca_candidate`, reasons and audit history. Confirmation stays with the operator.

### Kubernetes

- `aop kb` and `aop k8s` read-only SRE shortcuts
- pod, node, namespace, deployment, service, event, log, and description
  evidence
- Kubernetes incident investigation with deterministic classification
- optional Prometheus enrichment
- Ollama RCA and remediation guidance
- provider-neutral LLM routing with optional Kimi/Moonshot configuration
- deterministic AI token-budget and model-tier planning
- restored enterprise platform narrative and incident-pattern intelligence
  roadmap
- deterministic incident-pattern recurrence lookup through
  `aop memory patterns`
- pattern-aware Kubernetes investigation output in summary, JSON, and Markdown
- bounded pattern summaries in Kubernetes RCA prompt context
- Linux investigation summary recurrence hints
- JSON incident persistence, Chroma semantic memory, and exact-memory fallback
- unified, source-attributed operational knowledge retrieval through
  `aop knowledge search`
- Kubernetes RCA prompt integration for internal runbooks, reviewed external
  guidance, exact incident memory, and recurring patterns
- source-class prompt budgets and retrieval diagnostics
- shared unified retrieval adapter across RCA, incident analysis, and
  remediation
- Markdown and JSON reports
- provider-neutral evidence, alert, metric, timeline, and dashboard contracts

Primary showcase:

```bash
aop health
aop kb health
aop kb po
aop kb ev
aop kb inv -n ai-lab
```

### Linux

- native, read-only `aop linux` CLI
- CPU, memory, disk, network, process, service, log, kernel, boot, and security
  collectors
- NIC/interface-card evidence with link state, counters, carrier, speed,
  duplex, driver, firmware, and driver counters
- `/proc` scheduler, process-state, PSI, and VM-counter evidence
- cgroup v1/v2 detection and cgroup v2 CPU, memory, I/O, PID, event, and
  pressure evidence
- timed counter deltas for Linux internals and cgroups
- ordered disk investigation covering capacity, inodes, mount context,
  block devices, LVM, multipath, NFS, I/O latency, directory usage, recent
  large files, deleted-open files, and kernel storage errors
- command explanation through `aop linux explain`
- read-only disk investigation planning through `aop linux plan disk`
- read-only complex scenario plans through `aop linux plan scenario`
- human-readable and JSON output
- deterministic `aop investigate linux disk` classification
- disk severity, confidence, supporting evidence, evidence gaps, and safe next
  checks
- storage-layer disk findings for read-only block devices, multipath path
  loss, NFS mount risk, LVM free-space or thin-pool pressure, and I/O latency
- Linux-native disk incident memory with semantic-indexing fallback
- deterministic `aop investigate linux memory` classification for OOM, swap,
  `MemAvailable`, and cgroup memory events
- Linux-native memory incident persistence with semantic-indexing fallback
- deterministic `aop investigate linux cpu` classification for D-state, I/O
  wait, CPU saturation, high-load/low-CPU, and steal time
- Linux-native CPU incident persistence with semantic-indexing fallback
- deterministic `aop investigate linux network` classification for NIC state,
  carrier, errors/drops, routes, and resolver evidence
- Linux-native network incident persistence with semantic-indexing fallback
- deterministic `aop investigate linux service` classification for
  start-limit-hit, failed units, exit status, restart loops, and journal
  errors
- Linux-native service incident persistence with semantic-indexing fallback
- consolidated Linux investigation ladder in
  `docs/linux/LINUX_INVESTIGATION_LADDER.md`
- complex Linux scenario catalog exposed through v0.14 planning commands
- Kubernetes-to-Linux correlation training through
  `aop investigate k8s-linux`
- Kubernetes node-to-Linux correlation planning through
  `aop investigate k8s-node`
- curated Kubernetes issue knowledge through
  `aop investigate k8s-knowledge`
- Kubernetes investigation reports enriched with issue knowledge and Linux
  evidence guidance
- short Kubernetes expert shortcuts through `aop kx`
- short Linux expert shortcuts through `aop lx`
- deterministic Linux boot/kernel/grubby investigation through
  `aop investigate linux boot`
- host-level Linux correlation through `aop investigate linux host`
- container runtime troubleshooting planning through
  `aop investigate linux runtime`
- canonical enterprise investigation case model, confidence engine, reasoning
  summaries, audit events, and Linux memory adapter

Useful commands:

```bash
aop linux health
aop linux explain "df -hT"
aop investigate linux cpu
aop linux plan disk --path /var
aop linux plan scenario --list
aop linux plan scenario high-load
aop linux nic
aop linux nic --iface ens5
aop investigate linux network --iface ens5
aop investigate linux service --service nginx
aop investigate k8s-knowledge --symptom CrashLoopBackOff
aop investigate k8s-knowledge --symptom DiskPressure --format json
aop investigate k8s-linux --incident OOMKilled
aop investigate k8s-linux --incident DiskPressure --format json
aop investigate k8s-node --node worker-01 --condition DiskPressure
aop kx oom
aop kx disk
aop kx node
aop lx boot
aop lx grub
aop lx storage
aop lx dns
aop investigate linux boot
aop investigate linux host
aop investigate linux runtime --runtime containerd --symptom image-pull
aop linux disk --path /var
aop investigate linux memory
aop investigate linux memory --pid 4242
aop linux space --path /var
aop linux fs --path /var
aop linux internals --interval 5
aop linux cgroups --pid 1 --interval 5
aop linux all --json
aop investigate linux disk --path /var
```

The original authored `tshelper` materials remain preserved under
`docs/linux/tshelper-original/`. Do not rewrite or replace them.

## What Is Not Implemented

- Kubernetes and Prometheus adapters for the bounded autonomous loop
- general Linux cross-signal AI RCA across all Linux domains
- automatic Kubernetes-to-Linux live node evidence collection
- live Linux node evidence collection from Kubernetes incidents
- AWS and CloudWatch collectors
- live-validated Kimi/Moonshot production rollout, scoring, cost controls, and
  fallback policy
- operator web UI or FastAPI service
- Slack or Microsoft Teams notifications and approvals
- authentication, RBAC, tenant isolation, and company onboarding
- governed remediation execution
- production CI pipeline

Many directories are architectural placeholders. Confirm behavior through
imports, CLI registration, tests, and executable paths before claiming a
feature exists.

## Engineering Rules

- Evidence before AI.
- Deterministic interpretation before probabilistic reasoning.
- Never invent missing Linux, Kubernetes, AWS, or observability evidence.
- Keep collection read-only, bounded, shell-free, and explicit.
- Preserve typed Pydantic contracts between layers.
- Preserve provider abstraction around LLM integrations.
- Semantic-memory failure must fall back to exact structured memory.
- Do not hide programming defects behind fallback behavior.
- No consequential action without policy, audit, and human approval.
- Add tests with every behavioral change.

## Architecture Guidance

Do not add LangGraph merely because the project contains a placeholder for it.
The current linear workflow is understandable and sufficient for the proven
Kubernetes path. Introduce a graph orchestrator only when branching,
checkpointing, resumability, approval pauses, or multi-domain retries create a
real requirement.

RAG is partially present through structured incident history, embeddings,
Chroma, and hybrid retrieval. The next memory work should improve retrieval
quality, provenance, recurrence detection, and evaluation before adding more
frameworks.

Do not assume Grafana is the only dashboard or Prometheus is the only future
metrics source. AOP should own provider-neutral evidence and dashboard
contracts before building custom UI, graphing, alert triage, or multi-source
observability. See `docs/architecture/observability-dashboard-strategy.md`.

Kimi/Moonshot provider routing exists behind explicit configuration. Ollama
remains the default and validated local path. Do not claim live Kimi production
validation, cost controls, scoring, or fallback policy until those are tested
and documented.

## Recommended Next Sequence

1. Implement a read-only Kubernetes collector for one pod and container. Test identity mismatches, unavailable data and denied access.
2. Add time-bounded Prometheus queries and verify resource labels, freshness and empty results.
3. Replay the same incident with supporting, missing and contradictory evidence. Verify candidate reasoning and request budgets.
4. Validate live integrations separately in an isolated lab. Extend CI, filesystem coverage and retrieval evaluations as those fixtures become available.

The [roadmap](ROADMAP.md#remaining-v043-work) has acceptance criteria.
The next implementation should start from the integrated `main` branch.
Compare any unpublished local edits before applying them to this baseline.

## Handover Prompt

Use this with a new ChatGPT or Codex conversation:

```text
Work in the autonomous-ops-platform repository.

First read docs/PROJECT_HANDOVER.md. Then read only the implementation and
tests relevant to the requested task. Treat current source and tests as truth.

Preserve evidence-first troubleshooting, deterministic findings, typed
contracts, exact-memory fallback, read-only collection, and human-approved
remediation.

Do not claim placeholder modules as implemented. Do not introduce LangGraph or
another framework unless the requested workflow requires branching,
checkpointing, resumability, or approval pauses.

Do not hardcode Grafana-only, Prometheus-only, or Ollama-only assumptions.
Kimi/Moonshot is selectable through provider routing, but live validation and
enterprise controls are still pending.

Explain the operational reasoning before making substantial Linux changes,
then implement, test, document, commit, and push the completed work.

Task:
<describe the next task>
```
