# Autonomous Ops Platform: Codex Memory

Updated 29 December 2026

## Purpose

Autonomous Ops Platform helps engineers investigate Linux and Kubernetes
incidents. Its read-only investigation loop can gather evidence from several
Linux domains and produce a candidate. Operators retain responsibility for
validation and remediation.

Use [current status](CURRENT_STATUS.md) for the merge record and
[project handover](PROJECT_HANDOVER.md) for the implementation map. Earlier
entries below describe the state at each milestone.

Long-term product direction is preserved in:

```text
docs/AOP_PRODUCT_VISION.md
docs/architecture/enterprise-platform-evolution.md
docs/ROADMAP.md
docs/roadmap/incident-pattern-intelligence.md
docs/linux/LINUX_INVESTIGATION_LADDER.md
```

Read that file for roadmap, product, Linux, AWS, UI, Slack/Teams, company
onboarding, or platform-positioning work. It is the durable vision source.

Human-readable release notes are preserved in:

```text
docs/releases/
```

Use those files when handing the project to a future teammate, ChatGPT
conversation, or Codex session.

Observability, dashboard, alert-signal, and future provider strategy:

```text
docs/architecture/observability-dashboard-strategy.md
```

Use that file before building dashboards, graphs, telemetry contracts, alert
processing, or live-validated Kimi/Moonshot rollout.

The previous detailed 555-line memory remains recoverable from Git:

```bash
git show 526bdbc:docs/AUTONOMOUS_OPS_PLATFORM_MEMORY_LANE.md
```

Core loop:

```text
collect evidence -> classify -> recall history -> reason -> recommend -> persist
```

Remediation is advisory and non-destructive.

## Current Baseline

- Development version `0.43.0` on `main`, integrated at [63fa232](https://github.com/hemanthkumar-n/autonomous-ops-platform/commit/63fa2326e06fd16a061f0a647cfff95be3e5732a).
- Installable `aop` CLI, Python 3.11+, and 287 passing offline tests on Linux with Python 3.12.16.
- Both fixture demos stop at an 85% candidate. The [operator guide](INVESTIGATION_LOOP.md) explains the evidence and score.
- Live Kubernetes, Prometheus and model validation are separate from the offline suite.

## Implemented Runtime

```text
Kubernetes pods
  -> context collection: state, termination, resources, logs, events
  -> optional Prometheus enrichment
  -> deterministic primary classification per pod
  -> exact + semantic incident-memory retrieval
  -> Ollama RCA
  -> safe remediation guidance
  -> JSON incident memory + Chroma indexing
```

Semantic-memory failure degrades to exact structured memory. Missing memory
does not block analysis from current evidence.

## Latest Release Memory

### v0.43.0 development snapshot

The merged Linux registry contains memory, CPU, disk and network collectors.
AOP uses the affected host, path, interface or PID to check the origin of
evidence. The caller registers collectors explicitly. Autonomous collection
sets `persist=False`. An unrelated finding or an uncorroborated summary
cannot resolve the requested gap.

The [multi-collector demo](releases/v0.43-multi-collector-autonomous-investigation.md)
uses three requests and records 15 items. Three finding IDs support the
candidate. JSON goes to stdout and application logs go to stderr. The
[roadmap](ROADMAP.md#remaining-v043-work) tracks Kubernetes and metrics
adapters for the same loop.

### Earlier milestones

v0.42.0 makes unified retrieval the shared reasoning-agent path:

```text
incident + classification
  -> shared KnowledgeQuery adapter
  -> trusted guidance: 2 reserved items
  -> exact/recurring history: 1 reserved item
  -> optional semantic similarity: 1 reserved item
  -> bounded context + allocation diagnostics
```

Unused class slots are filled by ranked remaining matches. Token diagnostics
are deterministic estimates for context planning, not provider billing counts.

The same release adds the first bounded autonomous investigation loop:

```text
InvestigationCase -> evidence gaps -> bounded read-only plan
  -> registered collector -> normalized evidence
  -> confidence re-evaluation -> RCA candidate or safe stop
```

Linux memory is the first registered live collector. Attempts and successful
executions are counted separately, mismatched collector responses are rejected,
and `root_cause` remains unset until a later validation or human-confirmation
stage.

v0.41.0 introduces one source-aware retrieval boundary:

```text
internal runbooks + reviewed external guidance + exact history + patterns
  -> KnowledgeRetrievalResult
  -> bounded CLI/JSON/prompt output
  -> Kubernetes RCA context
```

Semantic history is opt-in and may degrade without blocking deterministic
retrieval. Every item carries source type, trust level, source attribution,
score, and a safety boundary.

v0.40.0 moves two external stories into reviewed guidance:

```text
original source
  -> reported facts and historical mitigation
  -> reusable read-only checks
  -> risky actions excluded
  -> bounded RAG eligibility
```

The reviewed cases cover CoreDNS OOM/DNS outage and Linux conntrack
exhaustion. Fifty-seven imported stories remain metadata-only.

v0.39.0 adds provenance-first external Kubernetes incident metadata:

```text
k8s.af index
  -> 59 attributed story records
  -> stable IDs and checksums
  -> historical metadata search
  -> source review required before RCA guidance
```

The snapshot stores links, technology tags, impact, and publication year. It
does not copy article bodies or claim that historical mitigations are current
solutions.

v0.38.0 adds the first runbook/RAG retrieval foundation:

```text
trusted runbook chunks
  -> deterministic retrieval
  -> bounded prompt context
  -> RCA guidance without document dumping
```

Runbook matches are guidance, not proof. If no trusted runbook matches, AOP
says that instead of inventing one.

v0.37.0 closes the two old remote feature branches safely:

```text
old feature branches
  -> inspect unique work
  -> port safe catalog runner idea
  -> keep current main as source of truth
```

`origin/feature/investigation-core-v022` is already absorbed into the current
enterprise investigation core. `origin/feature/aop-cli-transition` is
superseded by the current CLI, but its guarded troubleshooting runner idea is
now available through `aop catalog`.

v0.36.0 adds bounded pattern context to RCA prompts and Linux summaries:

```text
pattern_guidance
  -> bounded prompt context
  -> RCA sees recurrence without raw memory dump
  -> Linux summaries show exact recurrence hints
```

The context remains deterministic and bounded. Historical recurrence is still
a clue, not proof.

v0.35.0 wired pattern intelligence into Kubernetes investigation output:

```text
current Kubernetes incident
  -> exact historical fingerprint lookup
  -> pattern_guidance in workflow JSON
  -> summary and Markdown recurrence hints
```

Pattern memory remains bounded and deterministic. Historical recurrence is a
clue, not proof of root cause.

v0.34.0 added the first Incident Pattern Intelligence implementation:

```text
structured memory
  -> deterministic fingerprint
  -> grouped occurrences
  -> recurring pattern report
  -> aop memory patterns
```

This does not use AI similarity yet. It is deterministic recurrence detection
over local structured Kubernetes and Linux memory.

v0.33.0 restored the enterprise platform narrative:

```text
Reactive Operations
  -> AI-Assisted Incident Response
  -> Operational Learning Platform
  -> Autonomous Operational Intelligence
  -> Safe Self-Healing Platform Engineering
```

It also added the Incident Pattern Intelligence roadmap for fingerprints,
recurrence detection, clustering, and pattern-aware RCA.

v0.32.0 added AI token-budget and model-tier planning:

```text
raw evidence
  -> estimate tokens
  -> choose light / standard / deep / local tier
  -> avoid unnecessary model cost and context overflow
```

`aop ai budget` demonstrates this without calling any model.

v0.31.0 added provider-neutral LLM routing:

```text
LLMClient
  -> LLMRouter
  -> ollama by default
  -> kimi / moonshot when explicitly configured
```

Ollama remains the validated local demo path. Kimi/Moonshot support now has
provider code, settings, and offline routing tests, but live production
validation, provider scoring, cost controls, and fallback policy are still
future work.

v0.30.0 added the enterprise investigation core:

```text
InvestigationCase
  -> evidence
  -> gaps
  -> hypotheses
  -> confidence
  -> why / why-not
  -> decision
  -> audit timeline
```

This is the foundation for training agents to behave like enterprise-grade SRE
assistants instead of command wrappers. The first adapter converts Linux memory
investigations into canonical cases.

v0.29.0 added container runtime troubleshooting planning:

```bash
aop investigate linux runtime --runtime containerd --symptom image-pull
```

It trains AOP and SREs on runtime service state, kubelet relation, runtime
journals, image pulls, container creation, runtime storage, CNI, logs, PID
pressure, cgroups, Kubernetes symptoms, AWS/cloud context, and dangerous
actions to avoid first. It remains planner/read-only until live server trials.

v0.28.0 added Kubernetes node-to-Linux correlation planning:

```bash
aop investigate k8s-node --node worker-01 --condition DiskPressure
```

This maps Kubernetes node conditions to exact Linux host evidence commands
without SSH, node drain, kubelet restart, cleanup, or remediation.

v0.27.0 added host-level Linux correlation. This is the current broad Linux SRE
entry point:

```bash
aop investigate linux host
```

It runs disk, memory, CPU, network, boot, and optional service investigations,
then ranks the most urgent host diagnosis by severity and confidence. Child
domain checks run with persistence disabled so AOP stores one host-level memory
record instead of many duplicated records.

v0.26.0 deepened Linux disk investigation into storage-layer troubleshooting.
The same disk command remains the entry point:

```bash
aop investigate linux disk --path /var
```

It now collects and reasons over filesystem capacity, inodes, mount context,
block-device topology, read-only block-device state, LVM PV/VG/LV state,
multipath paths, NFS mountstats, iostat latency/utilization, deleted-open
files, recent large-file growth, and kernel storage errors.

New deterministic findings include:

- `block_device_read_only`
- `multipath_path_loss`
- `nfs_mount_risk`
- `lvm_low_free_space`
- `lvm_thin_pool_pressure`
- `storage_latency_pressure`

This preserves the original Linux-admin intent: AOP should not jump from
"write failed" to "delete files." It should first understand the filesystem,
storage, LVM, SAN, NFS, and latency reality.

Linux CLI:

```text
host health
  -> bounded read-only command collection
  -> CPU, memory, disk, network, process, service, log, kernel, boot, security
  -> scheduler/load, task states, PSI, VM counters, and cgroup evidence
  -> optional timed counter deltas and measured pressure
  -> ordered disk-space and inode investigation
  -> NIC/interface state, carrier, speed, duplex, driver, and counters
  -> normalized unavailable, permission, timeout, and error evidence
  -> human-readable or JSON output
```

Linux disk intelligence:

```text
ordered disk evidence
  -> deterministic parsing and classification
  -> primary diagnosis, severity, confidence, and evidence gaps
  -> safe next diagnostic action
  -> Linux-native JSON memory
  -> optional semantic indexing with structured fallback
```

Linux memory intelligence:

```text
ordered memory evidence
  -> deterministic parsing and classification
  -> OOM, active swap, low MemAvailable, cgroup OOM, and memory.high findings
  -> safe next diagnostic action
  -> Linux-native JSON memory
  -> optional semantic indexing with structured fallback
```

Linux CPU/load intelligence:

```text
ordered CPU and scheduler evidence
  -> deterministic parsing and classification
  -> D-state, I/O wait, CPU saturation, steal time, and high-load findings
  -> safe next diagnostic action
  -> Linux-native JSON memory
  -> optional semantic indexing with structured fallback
```

Linux network/NIC intelligence:

```text
ordered network and NIC evidence
  -> deterministic parsing and classification
  -> interface down, no carrier, errors/drops, route, and resolver findings
  -> safe next diagnostic action
  -> Linux-native JSON memory
  -> optional semantic indexing with structured fallback
```

Linux service intelligence:

```text
ordered systemd evidence
  -> deterministic parsing and classification
  -> start-limit, failed unit, exit status, restart-loop, and journal findings
  -> safe next diagnostic action
  -> Linux-native JSON memory
  -> optional semantic indexing with structured fallback
```

Linux investigation ladder:

```text
health
  -> explain
  -> plan
  -> collect domain evidence
  -> investigate deterministically
  -> persist memory
  -> correlate to Kubernetes, AWS, dashboards, and approvals
```

The current human-readable map is:

```text
docs/linux/LINUX_INVESTIGATION_LADDER.md
```

Kubernetes-to-Linux correlation training:

```text
aop investigate k8s-linux --list
aop investigate k8s-linux --incident OOMKilled
aop investigate k8s-linux --incident DiskPressure --format json
```

Implemented symptom mappings:

```text
OOMKilled
CrashLoopBackOff
ImagePullBackOff
ErrImagePull
CreateContainerConfigError
CreateContainerError
FailedScheduling
DiskPressure
MemoryPressure
NodeNotReady
```

The executable catalog is:

```text
app/agents/sre/k8s_linux_correlation_agent.py
app/memory/knowledgebase/kubernetes_linux_correlation_catalog.md
```

Curated Kubernetes issue knowledge:

```text
aop investigate k8s-knowledge --list
aop investigate k8s-knowledge --symptom CrashLoopBackOff
aop investigate k8s-knowledge --symptom DiskPressure --format json
```

Implemented issue memory:

```text
CrashLoopBackOff
ImagePullBackOff
ErrImagePull
OOMKilled
CreateContainerConfigError
CreateContainerError
FailedScheduling
DiskPressure
MemoryPressure
PIDPressure
NodeNotReady
NetworkUnavailable
```

The executable catalog is:

```text
app/agents/sre/kubernetes_issue_training_agent.py
app/memory/knowledgebase/kubernetes_issue_catalog.md
```

Kubernetes investigation guidance integration:

```text
aop investigate k8s -n ai-lab
aop investigate k8s -n ai-lab --format json
aop investigate k8s -n ai-lab --format markdown --output reports/incident.md
```

The workflow now includes:

```text
correlation_guidance
  -> Kubernetes issue knowledge
  -> Kubernetes-to-Linux evidence requirements
  -> safe next AOP commands
  -> do-not-assume rules
  -> evidence gaps
```

Kubernetes expert shortcuts:

```text
aop kx list
aop kx oom
aop kx crash
aop kx image
aop kx disk
aop kx node
aop kx explain DiskPressure --json
```

Linux expert shortcuts:

```text
aop lx list
aop lx boot
aop lx kernel
aop lx grub
aop lx storage
aop lx lvm
aop lx dns
aop lx nfs
aop lx limits
aop lx selinux
aop lx runtime
```

Linux boot/kernel/grubby investigation:

```text
aop investigate linux boot
aop investigate linux boot --recent-minutes 30 --format json
```

Classifies previous-boot panic/oops, current kernel panic/oops, kernel OOM,
hung tasks, kernel storage errors, kdump availability, running/default kernel
mismatch, risky boot args, and insufficient evidence.

Linux command reasoning:

```text
aop linux explain "df -hT"
  -> command purpose
  -> argument meaning
  -> troubleshooting value
  -> risk and root-read notes
  -> related next commands

aop linux plan disk --path /var
  -> read-only investigation order
  -> capacity, inode, mount, growth, deleted-open file, kernel, and I/O checks
  -> Kubernetes node and AWS/EBS correlation

aop linux plan scenario high-load
  -> senior Linux scenario planning
  -> symptoms, likely causes, first safe checks, interpretation, and traps
  -> Kubernetes, AWS, and cgroup correlation where relevant
```

Linux complex scenario memory:

```text
app/memory/knowledgebase/linux_complex_troubleshooting_scenarios.md
```

This is the source memory behind the v0.14 scenario planning CLI for high load
with low CPU, `D` state, memory/OOM, `df`/`du` mismatch, inode exhaustion,
read-only filesystems, file descriptor pressure, port conflicts, systemd
restart loops, kernel panic clues, LVM expansion mismatch, and container
runtime disk pressure.

General Linux cross-signal correlation and AI RCA are not implemented.
Original `tshelper` sources are preserved under
`docs/linux/tshelper-original/`.

Observability/dashboard direction:

```text
Prometheus and Grafana are useful integrations, not the whole AOP model.
AOP should own normalized evidence, alert-signal, timeline, and dashboard
contracts so CLI, UI, reports, chat, memory, and AI can share the same truth.
```

Implemented v0.15 contracts:

```text
MetricPoint
MetricSeries
AlertSignal
EvidenceItem
EvidenceTimeline
DashboardPanel
DashboardSnapshot
```

AI provider direction:

```text
Current implemented LLM provider: Ollama.
Optional provider: Kimi/Moonshot.
Kimi/Moonshot can be selected through `LLM_PROVIDER=kimi` or `moonshot` when
`MOONSHOT_API_KEY` is configured. Do not claim live production validation,
scoring, cost controls, or fallback policy yet.
```

## Kubernetes and Linux AI Criterion

Founder's authored LinkedIn source:

```text
app/memory/knowledgebase/linkedin_kubernetes_linux_criteria.md
```

Durable rule:

```text
Kubernetes symptom
  -> collect orchestration evidence
  -> determine whether a Linux node cause is plausible
  -> correlate node evidence when available
  -> state evidence gaps when unavailable
  -> never invent host facts
  -> recommend the next read-only aop linux command
```

This policy is active in the RCA, combined incident-analysis, and remediation
prompts through `app/prompts/shared/cross_domain.py`.

## Main Files

```text
app/cli/main.py
app/investigation/models.py
app/investigation/evidence_planner.py
app/investigation/autonomous_loop.py
app/investigation/confidence.py
app/investigation/linux_scope.py
app/investigation/collectors/
app/investigation/demo_multi_collector_loop.py
app/cli/investigate.py
app/cli/health.py
app/cli/kubernetes.py
app/cli/linux.py
app/orchestration/incident_workflow.py
app/orchestration/linux_cpu_workflow.py
app/orchestration/linux_disk_workflow.py
app/orchestration/linux_memory_workflow.py
app/orchestration/linux_network_workflow.py
app/orchestration/linux_service_workflow.py
app/tools/kubernetes/incident_context.py
app/tools/kubernetes/operations.py
app/tools/linux/operations.py
app/tools/linux/internals.py
app/schemas/linux.py
app/agents/linux/
app/agents/sre/incident_classifier.py
app/agents/sre/rca_agent.py
app/agents/sre/remediation_agent.py
app/prompts/shared/cross_domain.py
app/memory/knowledgebase/linkedin_kubernetes_linux_criteria.md
app/memory/knowledgebase/linux_complex_troubleshooting_scenarios.md
app/memory/knowledgebase/kubernetes_linux_correlation_catalog.md
app/memory/knowledgebase/kubernetes_issue_catalog.md
app/llm/client.py
app/llm/providers/ollama_provider.py
docs/architecture/observability-dashboard-strategy.md
app/memory/retrieval/hybrid_search.py
app/memory/incident_history/store_incident.py
app/memory/vectorstore/client.py
app/schemas/
tests/
```

Read only files relevant to the current task. Use README or ADRs only when
architecture history or setup details are specifically needed.

## Showcase Commands

For an offline run after [installation](setup/installation.md), use the
following commands from the repository root.

```bash
python -m app.investigation.demo_autonomous_loop
python -m app.investigation.demo_multi_collector_loop --format json
python -m unittest discover -s tests -q
```

The following examples include live checks. Confirm the host, kubeconfig,
namespace and provider settings first.

```bash
source venv/bin/activate
aop health
aop kb health
aop kb po
aop kb ev
aop linux health
aop linux explain "df -hT"
aop linux plan disk --path /var
aop linux disk --path /var
aop linux network
aop linux internals --interval 5
aop linux cgroups --pid 1 --interval 5
aop linux all --json
aop investigate linux disk --path /var
aop investigate linux memory --pid 4242
aop investigate linux cpu
aop investigate linux network --iface ens5
aop investigate linux service --service nginx
aop investigate k8s-knowledge --symptom CrashLoopBackOff
aop investigate k8s-knowledge --symptom DiskPressure --format json
aop investigate k8s-linux --incident OOMKilled
aop investigate k8s-linux --incident DiskPressure --format json
aop kx oom
aop kx disk
aop kx node
aop lx boot
aop lx grub
aop lx storage
aop lx dns
aop investigate linux boot
aop investigate k8s --namespace ai-lab
aop investigate k8s --namespace ai-lab \
  --format markdown \
  --output reports/incident.md
aop memory search --namespace ai-lab
```

Kubernetes shortcut reference:

```text
docs/KUBERNETES_CLI.md
docs/ROADMAP.md
docs/releases/
docs/architecture/observability-dashboard-strategy.md
app/memory/knowledgebase/kubernetes_linux_correlation_catalog.md
app/memory/knowledgebase/kubernetes_issue_catalog.md
```

Linux references:

```text
docs/LINUX_CLI.md
docs/linux/LINUX_EXPERTISE_BLUEPRINT.md
docs/linux/LINUX_INVESTIGATION_LADDER.md
docs/linux/tshelper-original/
app/memory/knowledgebase/linux_troubleshooting_command_catalog.md
app/memory/knowledgebase/linux_expert_shortcuts_catalog.md
```

Sample incidents:

```bash
kubectl apply -f kubernetes/incidents/imagepull/broken-nginx.yaml
kubectl apply -f kubernetes/incidents/oomkilled/oom-test.yaml
kubectl apply -f kubernetes/incidents/crashloop/crashloop-app.yaml
kubectl apply -f kubernetes/incidents/configerror/missing-configmap.yaml
kubectl apply -f kubernetes/incidents/failedscheduling/oversized-pod.yaml
```

Offline validation:

```bash
python -m unittest discover -s tests -v
git diff --check
```

## Configuration

Use `.env.example`. Local `.env`, generated data, audit ZIPs, `.DS_Store`,
and packaging metadata are ignored.

Important settings:

```text
PROMETHEUS_URL
ENABLE_METRICS_ENRICHMENT
OLLAMA_BASE_URL
LLM_MODEL_NAME
EMBEDDING_MODEL_NAME
INCIDENT_HISTORY_DIR=data/incidents
VECTORSTORE_PATH=data/vectorstore/chroma
SAFE_MODE=true
ENABLE_DESTRUCTIVE_REMEDIATION=false
```

## Engineering Rules

- Evidence before AI reasoning.
- Correlate Kubernetes symptoms with Linux node evidence when relevant.
- State missing host evidence explicitly; never infer invented Linux facts.
- Use the Linux command catalog as the canonical source for safe diagnostic
  commands, arguments, interpretation, and future collector expansion.
- Deterministic classification before LLM analysis.
- Keep typed Pydantic contracts between layers.
- Agents use provider clients, not vendor transports directly.
- Do not hardcode Grafana-only, Prometheus-only, or Ollama-only assumptions.
- Preserve exact-memory fallback when semantic memory is unavailable.
- Do not hide programming errors behind fallback behavior.
- No destructive remediation without explicit policy and approval controls.
- Keep changes scoped; add tests when behavior changes.
- Do not expand into new domains until the Kubernetes path stays stable.

## Known Gaps

- Kubernetes and Prometheus live integration is not currently validated.
- Kubernetes issue knowledge and Kubernetes-to-Linux correlation now enrich
  live Kubernetes investigation reports, but they still do not automatically
  collect Linux node evidence.
- Kimi/Moonshot provider routing is implemented, but live validation and
  enterprise fallback/cost controls are not complete.
- FastAPI and most non-Kubernetes domain modules are placeholders.
- Test coverage is focused, not comprehensive.
- RCA/remediation outputs are prose rather than structured action contracts.
- No CI pipeline yet.
- ADR numbering contains an older duplicate Prometheus ADR.

## Next Priorities

1. Add a read-only Kubernetes collector that checks pod and container identity.
2. Add bounded Prometheus history with explicit limits and sample timestamps.
3. Test competing hypotheses across workload, node and metrics evidence.
4. Expand fixed retrieval cases and validate the live showcase independently.

See the [roadmap](ROADMAP.md#remaining-v043-work) for the detailed checks.

## Codex Startup Rule

Start with `docs/PROJECT_HANDOVER.md`, then use this file as compact
implementation memory. Inspect only the files needed for the requested task.
Also read `docs/AOP_PRODUCT_VISION.md` when the task affects product direction
or roadmap. Treat current source and tests as truth for implemented behavior
when older docs disagree.
Read `docs/architecture/observability-dashboard-strategy.md` before dashboard,
graph, telemetry, alert-processing, or provider-routing work.
