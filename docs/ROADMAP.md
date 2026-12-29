# AOP Roadmap

Updated 29 December 2026

This roadmap is the public project direction for future contributors, ChatGPT
handoffs, and Codex sessions. It separates implemented work from planned work
so the project remains honest and easy to explain.

## Current Baseline

```text
Development version: v0.43.0
Status: Linux multi-collector investigation integrated
```

The [offline demo](releases/v0.43-multi-collector-autonomous-investigation.md)
checks CPU, disk and network evidence in a single bounded case.

v0.42.0 adds source-class prompt budgets and completes reasoning-agent
adoption while introducing the first bounded autonomous evidence loop:

```text
trusted guidance + historical context + optional semantic similarity
  -> reserved class capacity
  -> fill unused slots by rank
  -> prompt-selection diagnostics
  -> RCA + analysis + remediation

InvestigationCase -> evidence gaps -> registered read-only collector
  -> normalized evidence -> confidence re-evaluation
  -> explicit RCA candidate or bounded safe stop
```

v0.41.0 unifies current operational knowledge retrieval:

```text
runbooks + reviewed guidance + exact incidents + recurring patterns
  -> normalized provenance and ranking
  -> optional semantic similarity
  -> bounded CLI and RCA context
```

v0.40.0 adds source-backed reviewed DNS and conntrack guidance:

```text
historical story
  -> source review
  -> facts versus reusable checks
  -> risky actions excluded
  -> bounded RAG
```

v0.39.0 adds external Kubernetes failure-story metadata:

```text
k8s.af
  -> metadata-only import
  -> provenance and review state
  -> historical story search
  -> no unreviewed solution claims
```

v0.38.0 adds the first runbook/RAG retrieval foundation:

```text
trusted runbook chunks
  -> deterministic retrieval
  -> bounded Runbook/RAG prompt context
  -> guidance without proof inflation
```

v0.37.0 closes stale feature branches and ports the useful safe catalog runner:

```text
old branch ideas
  -> reviewed against current main
  -> safe catalog executor
  -> aop catalog list/search/run
```

v0.36.0 adds bounded pattern context to RCA prompts and Linux summaries:

```text
exact recurrence
  -> bounded pattern summary
  -> RCA prompt context
  -> Linux CLI recurrence hints
```

v0.35.0 wires pattern intelligence into Kubernetes investigation output:

```text
current incident
  -> exact historical pattern lookup
  -> pattern_guidance
  -> summary / JSON / Markdown output
```

v0.34.0 adds the first Incident Pattern Intelligence implementation:

```text
structured memory
  -> deterministic fingerprint
  -> grouped occurrences
  -> recurring pattern report
```

v0.33.0 restores the enterprise platform narrative:

```text
Reactive Operations
  -> AI-Assisted Incident Response
  -> Operational Learning Platform
  -> Autonomous Operational Intelligence
  -> Safe Self-Healing Platform Engineering
```

It also adds the Incident Pattern Intelligence roadmap:

```text
fingerprints
  -> recurrence detection
  -> similarity clustering
  -> pattern-aware RCA
  -> trend visibility
```

v0.32.0 adds AI token-budget and model-tier planning:

```text
evidence text
  -> deterministic token estimate
  -> light / standard / deep / local tier
  -> visible budget decision
```

v0.31.0 adds provider-neutral LLM routing:

```text
LLMClient
  -> LLMRouter
  -> ollama by default
  -> kimi / moonshot when explicitly configured
```

v0.30.0 added the enterprise investigation core:

```text
domain investigation
  -> canonical InvestigationCase
  -> evidence gaps and hypotheses
  -> deterministic confidence and why / why-not reasoning
  -> RCA candidate or collect-more-evidence decision
  -> audit trail
```

Implemented commands:

```bash
aop linux explain "df -hT"
aop linux plan disk --path /var
aop linux plan scenario --list
aop linux plan scenario high-load
aop linux disk --path /var
aop investigate linux disk --path /var
aop investigate linux memory
aop investigate linux memory --pid 4242
aop linux nic
aop linux nic --iface ens5
aop investigate linux cpu
aop investigate linux network --iface ens5
aop investigate linux service --service nginx
aop investigate k8s-knowledge --symptom CrashLoopBackOff
aop investigate k8s-knowledge --symptom DiskPressure --format json
aop investigate k8s-linux --incident OOMKilled
aop investigate k8s-linux --incident DiskPressure --format json
aop investigate k8s -n ai-lab
aop kx oom
aop kx disk
aop kx node
aop lx boot
aop lx kernel
aop lx grub
aop lx storage
aop lx dns
aop investigate linux boot
aop investigate linux host
aop investigate k8s-node --node worker-01 --condition DiskPressure
aop investigate linux runtime --runtime containerd --symptom image-pull
aop runbooks list
aop runbooks search --domain kubernetes --incident-type MemoryExhaustion --text "OOMKilled cgroup memory limit"
aop runbooks sources
aop runbooks stories search --technology CoreDNS --text "DNS OOM outage"
aop runbooks review queue
aop runbooks review show review-k8s-dns-coredns-oom-zalando-2019
```

The human-readable Linux ladder is maintained in
`docs/linux/LINUX_INVESTIGATION_LADDER.md`.

## Completed Linux And Data Foundation

v0.30 added the canonical enterprise investigation case model, confidence
engine, reasoning summaries, audit events, and Linux memory adapter.
v0.29 added container runtime troubleshooting planning for containerd, CRI-O,
Docker, kubelet relation, image pulls, runtime storage, CNI, logs, PID
pressure, and cgroups.
v0.28 added Kubernetes node-to-Linux correlation planning for DiskPressure,
MemoryPressure, PIDPressure, NetworkUnavailable, and Ready=False.
v0.27 added host-level correlation across existing Linux domain
investigations.
v0.26 deepened deterministic Linux disk investigation with block-device, LVM,
multipath, NFS, and I/O latency evidence.
v0.25 added deterministic Linux boot, kernel, kdump, grubby/default-kernel,
and boot-argument investigation.
v0.24 added short Linux expert shortcuts for boot, kernel, grubby, storage,
LVM, DNS, NFS, limits, SELinux, and container runtime troubleshooting.
v0.23 added short Kubernetes expert shortcuts for common SRE troubleshooting
symptoms while reusing the v0.20/v0.21 knowledge and correlation catalogs.
v0.22 integrated Kubernetes issue knowledge and Kubernetes-to-Linux
correlation guidance into the main Kubernetes investigation summary, JSON, and
Markdown reports.
v0.21 added curated Kubernetes issue knowledge for pod failures, scheduling
failures, and node conditions, backed by source-controlled memory and official
Kubernetes documentation links.
v0.20 added explicit Kubernetes-to-Linux symptom correlation training for
OOMKilled, CrashLoopBackOff, image pull failures, config/startup failures,
scheduling failures, DiskPressure, MemoryPressure, and NodeNotReady.
v0.19 documented the current Linux troubleshooting ladder for future
contributors, demos, and AI handoffs.
v0.18 added deterministic Linux systemd service failure and restart-loop
investigation.
v0.17 added deterministic Linux NIC, route, and resolver investigation.
v0.16 added deterministic Linux CPU, load, D-state, I/O-wait, and steal-time
investigation.
v0.15 added typed `MetricPoint`, `MetricSeries`, `AlertSignal`,
`EvidenceItem`, `EvidenceTimeline`, `DashboardPanel`, and `DashboardSnapshot`
contracts.
v0.14.2 added Linux NIC/interface-card evidence.
v0.14.1 added deterministic Linux memory and OOM investigation.
v0.14.0 exposed complex Linux troubleshooting scenarios through the CLI.
v0.13 completed the Linux disk reasoning loop:

```text
explain command
  -> plan disk investigation
  -> collect disk evidence
  -> diagnose deterministic disk findings
  -> explain why the next check matters
```

Implemented scenario plans include high load with low CPU, `D` state, OOM,
file descriptor exhaustion, port conflicts, systemd restart loops, kernel
panic clues, `df`/`du` mismatch, inode exhaustion, deleted-open files,
read-only remounts, LVM expansion mismatch, container runtime disk pressure,
and Kubernetes symptoms that require Linux node correlation.

## Remaining v0.43 work

The [Linux loop](INVESTIGATION_LOOP.md) already handles memory, CPU, disk
and network checks. The [current baseline](CURRENT_STATUS.md) records what
passed. The following milestones describe planned work.

### 1. Kubernetes read-only collector

Start with one pod in one namespace and one cluster. Reuse the
[incident context collector](../app/tools/kubernetes/incident_context.py)
and the [request and result contracts](../app/investigation/autonomous_loop.py).
Keep the set of API reads explicit. Record the workload identity, the
container's last termination state and the observed node.

An offline test should distinguish an OOM kill from a generic restart.
A different pod, a missing container, denied access or an absent termination
reason must leave the relevant gap open. No node connection or workload
change should follow automatically.

### 2. Bounded Prometheus history

Reuse the [Prometheus client](../app/tools/prometheus/prometheus_client.py)
behind a small set of named queries. Bound the time window, sample count and
request timeout. Retain the query identity, resource labels and timestamps
with each observation.

Test complete data, empty responses, stale samples, mismatched labels and
timeouts. A missing sample must stay unknown. A valid zero is an observation.

### 3. End-to-end evidence and retrieval checks

Replay a pod restart with competing explanations. Compare the container
limit, the correct node's Linux memory observations and the metrics window
before and after the restart. Remove one signal and verify that the case
records the uncertainty. Repeat with contradictory evidence and a one-request
budget. The result must leave `root_cause` unset.

Maintain fixed Linux and Kubernetes retrieval cases with expected sources,
minimum source-class coverage and prompt-size limits. Check that unreviewed
guidance stays out of the reasoning context and that exact history remains
available if semantic retrieval fails.

Record live lab validation separately from fixture results. Preserve the
read-only boundary and review [incident pattern intelligence](roadmap/incident-pattern-intelligence.md)
before changing how history influences a case.

## Strategic Phases

### Phase 5: Incident Pattern Intelligence

- incident fingerprints
- recurrence tracking
- incident clustering
- pattern-aware RCA
- trend awareness

### Phase 6: Agentic Orchestration

- planner agents
- execution-preparation agents
- approval waits
- guarded retries
- LangGraph, AutoGen, or similar only when branching/resumability requires it

### Phase 7: Shared Organizational Intelligence

- runbook intelligence
- multi-agent memory
- team/service ownership context
- previous fix outcome learning
- ticket and chat history as governed context

### Phase 8: Enterprise Platform Evolution

- FastAPI service layer
- operator UI
- authentication and RBAC
- audit workflows
- approval systems
- multi-tenant/company onboarding
- portable enterprise deployment

## Later Roadmap

### Operator UI

- active Linux and Kubernetes incidents
- evidence timeline
- deterministic findings
- AI RCA and remediation guidance
- command explanations
- historical similar incidents
- approval state

### AWS Operational Intelligence

- CloudWatch metrics and logs
- EC2, EBS, ELB/ALB, RDS, Lambda, EKS, IAM, VPC, Route 53, and S3
- CloudTrail change correlation
- AWS Health context

### Slack and Microsoft Teams

- incident notifications
- approve, reject, defer, and escalate actions
- execution and validation updates
- audit trail back to the canonical AOP incident record

### Kimi / Moonshot Provider

Kimi/Moonshot provider routing is implemented behind explicit configuration.
Ollama remains the default and validated local runtime. Next provider work is
live validation, provider scoring, cost controls, fallback policy, and
observability around model calls.

## Roadmap Rules

- Evidence before AI.
- Linux expertise is a product differentiator.
- Do not claim planned capabilities as implemented.
- Do not hardcode Grafana-only, Prometheus-only, or Ollama-only assumptions.
- New domains should use typed contracts and adapters.
- Consequential action requires human approval, audit, and policy controls.
