# Changelog

All notable changes to Autonomous Ops Platform will be documented here.

---

## v0.43.0 · Unreleased

- Registered read-only CPU, disk and network collectors alongside memory.
- Preserved path, interface and process scope and required corroborating
  evidence before a finding can close an investigation gap.
- Added per-domain summaries and an offline investigation of CPU saturation,
  filesystem usage and carrier loss in one case.
- Sent application logs to stderr so JSON output on stdout can be parsed.
- Documented [installation](docs/setup/installation.md), the
  [investigation loop](docs/INVESTIGATION_LOOP.md) and the
  [integration record](docs/CURRENT_STATUS.md#integration-record).

---

## v0.42.0 - Source-Class Prompt Budgets And Agent Adoption

Date: 2026-10-09

### Added

- source-class prompt allocation across trusted guidance, exact/recurring
  history, and optional semantic similarity
- typed prompt-selection diagnostics with available counts, selected counts,
  class budgets, and deterministic token estimates
- shared Kubernetes incident-to-knowledge adapter for reasoning agents
- unified retrieval adoption in RCA, incident-analysis, and remediation agents
- CLI retrieval diagnostics for future UI and evaluation consumers
- bounded autonomous evidence-planning loop over the canonical investigation
  case
- registered read-only collector boundary with Linux memory as the first live
  collector adapter
- explicit RCA candidate contract, why/why-not reasoning, request/step budgets,
  and audit events
- separate attempted and successful collector counters
- collector request-ID validation before evidence is accepted
- tests for source diversity, diagnostics, and migrated agent consumers

### Safety

- semantic retrieval remains opt-in and does not silently add model calls
- unused source-class slots may be filled by ranked results, but available
  lower-volume classes receive their reserved slots first
- token counts are deterministic estimates for prompt planning, not provider
  billing measurements
- no SSH, service restart, Kubernetes mutation, or autonomous remediation was
  added
- autonomous collection can call only explicitly registered read-only
  collectors; root cause remains unconfirmed until later validation

---

## v0.41.0 - Unified Operational Knowledge Retrieval

Date: 2026-08-14

### Added

- one typed query and result contract across AOP operational knowledge
- normalized provenance for internal runbooks, reviewed external guidance,
  exact incident memory, recurring patterns, and optional semantic memory
- `aop knowledge search` summary, JSON, and bounded prompt output
- live evidence references and source attribution on retrieved items
- deterministic offline-first behavior with explicit semantic degradation
- unified knowledge context in Kubernetes RCA prompts
- tests for provenance, exact history, recurrence, prompt bounds, CLI output,
  and semantic fallback

### Safety

- Semantic retrieval is opt-in and never blocks deterministic retrieval.
- Historical incidents and recurring patterns remain clues, not proof.
- Retrieved commands remain advisory; this release adds no remote execution or
  infrastructure mutation.

---

## v0.40.0 - Source-Reviewed DNS And Conntrack Guidance

Date: 2026-08-14

### Added

- source-backed external knowledge review contracts
- reviewed CoreDNS OOM/DNS outage and Linux conntrack exhaustion knowledge
- explicit separation of reported symptoms, root cause, mitigations, reusable
  checks, applicability, and risky historical actions
- `aop runbooks review queue`, `show`, and `search`
- guidance-reviewed external knowledge in bounded RAG retrieval
- tests for source linkage, queue state, RAG ranking, CLI review output, and
  exclusion of mutation examples from safe guidance

### Safety

- Only `guidance_reviewed` records enter bounded RAG.
- Historical resource values and privileged sysctl mutation remain excluded
  from reusable guidance.
- Reviewed source knowledge remains a clue, not proof for the current cluster.

---

## v0.39.0 - External Kubernetes Failure Story Import

Date: 2026-08-14

### Added

- provenance-first external incident metadata contracts
- structured k8s.af HTML parser and metadata-only importer
- committed snapshot of 59 public Kubernetes failure-story links with
  technology and impact metadata
- stable story IDs, source checksums, URL deduplication, and publication-year
  extraction
- `aop runbooks import k8s-af`, `aop runbooks sources`, and
  `aop runbooks stories search`
- tests for parsing, deduplication, offline import, search ranking, CLI safety
  output, and bundled snapshot integrity

### Safety

- Linked article bodies are not copied into AOP.
- Imported records remain `metadata_only`, `license_status=unverified`, and
  `source_review_required`.
- Historical stories do not enter RCA as verified root cause or remediation.

---

## v0.38.0 - Runbook RAG Retrieval Foundation

Date: 2026-08-14

### Added

- source-controlled runbook chunk schema for trusted operational guidance
- deterministic runbook retrieval by domain, incident type, and text terms
- bounded prompt formatter for runbook/RAG context
- `aop runbooks list` and `aop runbooks search`
- Kubernetes RCA prompt integration for bounded runbook context
- tests for retrieval scoring, prompt bounds, no-match behavior, RCA prompt
  context, and CLI output

### Safety

- Runbook matches are guidance, not proof.
- AOP does not dump full runbooks into prompts.
- No remediation, SSH, Kubernetes mutation, or Linux state change is added.
- If no trusted runbook chunk matches, AOP says so instead of inventing one.

---

## v0.37.0 - Safe Catalog Runner And Branch Closure

Date: 2026-08-14

### Added

- `aop catalog` CLI for listing, searching, and safely running known
  troubleshooting catalog commands
- bounded, shell-free troubleshooting catalog executor
- skip guards for commands with placeholders, root-only reads, and careful
  production scans
- tests for catalog execution, placeholder skipping, careful-read skipping, and
  CLI output

### Branch Review

- `origin/feature/investigation-core-v022` is already absorbed into current
  `main` through the enterprise investigation core and follow-up fixes.
- `origin/feature/aop-cli-transition` is superseded by current AOP CLI work;
  its useful guarded-runner idea was ported into the current catalog design.

### Safety

- No troubleshooting catalog command runs automatically.
- Execution remains opt-in, read-only, bounded, and shell-free.
- Commands needing live incident values are skipped instead of guessed.

---

## v0.36.0 - Pattern Context RCA And Linux Summaries

Date: 2026-08-14

### Added

- bounded incident-pattern context in Kubernetes RCA prompts
- Linux recurrence hints in summary output for disk, memory, CPU, network,
  service, boot/kernel, and host investigations
- tests for prompt context, workflow RCA wiring, and Linux summary rendering

### Safety

- Pattern memory is summarized before entering prompts.
- Historical recurrence remains a clue, not proof.
- Linux JSON investigation contracts remain stable.

---

## v0.35.0 - Pattern-Aware Investigation Output

Date: 2026-08-14

### Added

- pattern guidance contract on Kubernetes workflow responses
- exact historical pattern lookup for active Kubernetes incidents
- pattern memory rendering in summary, JSON, and Markdown investigation output
- tests for active-incident pattern guidance and CLI rendering

### Safety

- Historical recurrence is still treated as a clue, not proof of root cause.
- Pattern memory is not sent to an LLM yet.
- No remediation or infrastructure mutation is introduced.

---

## v0.34.0 - Incident Pattern Intelligence

Date: 2026-08-14

### Added

- deterministic incident pattern schemas for recurring memory analysis
- Kubernetes and Linux pattern fingerprint builders
- structured-memory recurrence lookup across Kubernetes and Linux incident
  history files
- `aop memory patterns` CLI command with summary and JSON output
- focused tests for fingerprints, recurrence filtering, and CLI output

### Safety

- Pattern matching is deterministic recurrence detection only.
- Historical similarity is treated as a clue, not proof of root cause.
- No remediation or infrastructure mutation is introduced.

---

## v0.33.0 - Enterprise Platform Narrative Restoration

Date: 2026-08-14

### Added

- restored enterprise platform evolution narrative from the early project
  README
- enterprise architecture direction document
- Incident Pattern Intelligence roadmap for fingerprints, recurrence,
  clustering, and pattern-aware RCA
- v0.33 release memory for future contributors and AI handoffs

### Changed

- README now presents AOP as an enterprise SRE intelligence platform before it
  lists the command surface
- roadmap now points to v0.34 Incident Pattern Intelligence instead of the old
  v0.31 adapter plan

---

## v0.32.0 - AI Token Budget And Model Tier Policy

Date: 2026-08-14

### Added

- deterministic token estimation helpers for prompt/evidence planning
- model-tier policy for light, standard, deep, and local reasoning paths
- `aop ai budget` CLI command for zero-cost model-tier planning demos
- configuration for light, standard, and deep model names and input budgets
- tests for token budget boundaries, model-tier selection, and AI CLI output

### Changed

- AOP now has a governance layer before live multi-model routing, so agents can
  learn when to classify cheaply, reason normally, escalate deeply, or stay
  local for remediation planning.

---

## v0.31.0 - LLM Provider Routing

Date: 2026-08-14

### Added

- provider router so agents can select `ollama`, `kimi`, or `moonshot`
  through one LLM client boundary
- Kimi/Moonshot provider support behind explicit configuration
- offline LLM routing tests that avoid live network calls

### Changed

- Ollama remains the default local provider
- Kimi/Moonshot is documented as configurable provider support, not a
  validated live production integration

---

## v0.30.0 - Enterprise Investigation Core

Date: 2026-08-14

### Added

- canonical `InvestigationCase` model for enterprise-grade agent reasoning
- normalized affected resources, evidence gaps, hypotheses, knowledge matches,
  historical matches, decisions, resolution records, and audit events
- deterministic confidence policy and case evaluator
- why / why-not reasoning summary builder
- investigation orchestrator that evaluates cases and appends audit timeline
  events
- Linux memory investigation adapter that converts deterministic memory
  findings into canonical cases
- dry-run Linux memory investigation case entrypoint for fixture or live
  read-only memory evidence
- tests for confidence scoring, blocked RCA gaps, contradiction handling,
  reasoning summaries, audit events, and Linux memory case adaptation

### Changed

- unset integer environment variables now use documented defaults without
  warning; warnings are reserved for explicitly invalid configured values

### Safety

This is an enterprise reasoning foundation. It does not collect new evidence
by itself, mutate infrastructure, remediate incidents, or override domain
investigator safety boundaries.

---

## v0.29.0 - Container Runtime Troubleshooting Planner

Date: 2026-08-14

### Added

- `aop investigate linux runtime`
- runtime planner for `containerd`, `crio`/`cri-o`, and `docker`
- symptom planning for image pulls, container creation, runtime disk pressure,
  NodeNotReady, runtime-down, CNI/network failures, container log pressure,
  PID pressure, and cgroup issues
- evidence plans for runtime service state, kubelet relation, journals,
  runtime storage paths, runtime inventory, CNI, process/cgroup pressure,
  Kubernetes symptoms, and AWS/cloud context
- dangerous-action guidance for runtime restarts, kubelet restarts, runtime
  directory deletion, and image pruning
- JSON and summary output
- tests for runtime aliases, symptom aliases, containerd, CRI-O, Docker,
  dangerous actions, CLI summary, CLI JSON, and list output

### Safety

This release remains planner/read-only. It does not restart runtimes, restart
kubelet, prune images, delete runtime directories, modify CNI, alter cgroups,
or execute remediation. Live execution stays reserved for later server trials.

---

## v0.28.0 - Kubernetes Node To Linux Correlation

Date: 2026-08-14

### Added

- `aop investigate k8s-node`
- node-condition planner for `DiskPressure`, `MemoryPressure`, `PIDPressure`,
  `NetworkUnavailable`, `ReadyFalse`, and `NodeNotReady`
- Linux evidence plans that point Kubernetes node symptoms to
  `aop investigate linux host`, disk/storage, memory, process/cgroup, network,
  kubelet, and container runtime checks
- JSON and summary output for node-to-Linux plans
- supported-condition listing through `--list-conditions`
- tests for condition normalization, DiskPressure, PIDPressure, multi-condition
  priority, CLI summary, CLI JSON, default NodeNotReady planning, and version
  reporting

### Safety

The command is a planner. It does not SSH into nodes, mutate Kubernetes
objects, drain nodes, restart kubelet/runtime, delete images, clean files, or
execute Linux remediation.

---

## v0.27.0 - Linux Host-Level Correlation

Date: 2026-08-14

### Added

- `aop investigate linux host`
- host-level schema for domain summaries, correlated findings, evidence gaps,
  and one primary host diagnosis
- Linux host workflow that runs disk, memory, CPU, network, boot, and optional
  service investigations with child persistence disabled
- Linux host incident memory persistence under `linux.host`
- CLI summary and JSON output for cross-domain host diagnosis
- tests for host workflow ranking, single memory persistence, CLI summary,
  JSON output, and version reporting

### Safety

The host investigation only orchestrates existing read-only investigators. It
does not restart services, clean files, repair filesystems, modify kernels,
change networking, alter cgroups, or execute remediation.

---

## v0.26.0 - Linux Storage, LVM, Multipath, and NFS Investigation

Date: 2026-08-14

### Added

- deeper `aop investigate linux disk` storage-layer evidence
- read-only collection for block-device topology, LVM PV/VG/LV state,
  multipath paths, NFS mountstats, and block-device latency/utilization
- deterministic findings for read-only block devices, multipath path loss,
  NFS mount risk, LVM low-free-space, LVM thin-pool pressure, and storage
  latency pressure
- CLI summary lines for mount context, I/O sample, LVM volume groups,
  multipath records, and NFS mount records
- release memory for v0.26 storage troubleshooting depth
- tests for NFS, multipath, LVM thin-pool pressure, I/O latency, collector
  safety, and CLI rendering

### Safety

The investigation remains read-only. It does not run `fsck`, `mkfs`, `mount`,
`umount`, `lvextend`, `lvremove`, `multipathd`, cleanup, resize, or repair
commands.

---

## v0.25.0 - Linux Boot, Kernel, and grubby Investigation

Date: 2026-08-14

### Added

- `aop investigate linux boot`
- read-only boot/kernel evidence collector for running kernel, boot args,
  boot history, current and previous boot logs, kdump, and grubby inventory
- deterministic findings for previous boot panic/oops, current kernel
  panic/oops, kernel OOM, hung tasks, kernel storage errors, kdump
  unavailable, running/default kernel mismatch, risky boot args, and
  insufficient evidence
- Linux boot/kernel incident memory persistence
- tests for agent parsing, workflow persistence, collector safety, and CLI
  summary/JSON output

### Safety

The investigation does not change default kernels, boot arguments, GRUB
configuration, kdump configuration, kernel parameters, drivers, filesystems,
or reboot state.

---

## v0.24.0 - Linux Expert Shortcuts

Date: 2026-08-14

### Added

- top-level `aop lx` shortcut group
- `aop lx list`
- Linux expert shortcuts for boot, kernel, grubby, storage, LVM, DNS, NFS,
  limits, SELinux, and container runtime troubleshooting
- shortcut output with first safe checks, next AOP commands, dangerous
  commands to avoid, do-not-assume rule, Kubernetes relation, and cloud
  relation
- JSON output through `aop lx explain <topic> --json`
- Linux shortcut memory at
  `app/memory/knowledgebase/linux_expert_shortcuts_catalog.md`
- tests for Linux shortcut listing, boot/grub/storage guidance, and JSON
  guardrails

### Boundary

Shortcuts are read-only knowledge guidance. They do not change kernels, boot
arguments, filesystems, routes, SELinux mode, services, mounts, limits, or
container runtime state.

---

## v0.23.0 - Kubernetes Expert Shortcuts

Date: 2026-08-11

### Added

- top-level `aop kx` shortcut group
- `aop kx list`
- Kubernetes expert shortcuts such as `oom`, `crash`, `image`, `disk`,
  `memory`, `node`, `network`, `schedule`, `config`, and `runtime`
- shortcut output that combines Kubernetes issue knowledge and Linux
  correlation guidance
- JSON shortcut output through `aop kx explain <symptom> --json`
- tests for shortcut listing, aliases, summary output, and JSON output

### Boundary

Shortcuts reuse existing knowledge and correlation catalogs. They do not add
new live collection behavior or mutate Kubernetes/Linux state.

---

## v0.22.0 - Kubernetes Investigation Guidance Integration

Date: 2026-08-08

### Added

- `IncidentKnowledgeGuidance` workflow schema
- `correlation_guidance` in Kubernetes workflow responses
- automatic mapping from classified Kubernetes symptoms to curated
  Kubernetes issue knowledge
- automatic mapping from classified Kubernetes symptoms to Linux evidence
  guidance
- summary output guidance for `aop investigate k8s`
- JSON and Markdown report guidance for `aop investigate k8s`
- tests for workflow enrichment and report rendering

### Boundary

The enriched report recommends safe next evidence commands. It does not SSH to
nodes or collect Linux host evidence automatically.

---

## v0.21.0 - Kubernetes Issue Knowledge Catalog

Date: 2026-08-08

### Added

- `aop investigate k8s-knowledge`
- `aop investigate k8s-knowledge --list`
- curated Kubernetes issue knowledge schemas
- source-aware issue memory for `CrashLoopBackOff`, `ImagePullBackOff`,
  `ErrImagePull`, `OOMKilled`, `CreateContainerConfigError`,
  `CreateContainerError`, `FailedScheduling`, `DiskPressure`,
  `MemoryPressure`, `PIDPressure`, `NodeNotReady`, and
  `NetworkUnavailable`
- safe kubectl commands, safe AOP commands, Linux evidence needs,
  do-not-assume rules, escalation signals, and official source metadata
- knowledgebase memory at
  `app/memory/knowledgebase/kubernetes_issue_catalog.md`
- tests for Kubernetes issue knowledge lookup and CLI output

### Boundary

This release creates a curated knowledge baseline from trusted Kubernetes
documentation. It does not blindly scrape public issue trackers or inject the
knowledge into live `aop investigate k8s` reports yet.

---

## v0.20.0 - Kubernetes To Linux Correlation Training

Date: 2026-08-08

### Added

- `aop investigate k8s-linux`
- `aop investigate k8s-linux --list`
- structured Kubernetes-to-Linux correlation schemas
- source-controlled symptom mapping for `OOMKilled`, `CrashLoopBackOff`,
  `ImagePullBackOff`, `ErrImagePull`, `CreateContainerConfigError`,
  `CreateContainerError`, `FailedScheduling`, `DiskPressure`,
  `MemoryPressure`, and `NodeNotReady`
- Linux evidence recommendations, Kubernetes checks, cloud/AWS checks,
  memory notes, and explicit "do not assume" guidance for each symptom
- knowledgebase memory at
  `app/memory/knowledgebase/kubernetes_linux_correlation_catalog.md`
- tests for correlation catalog behavior and CLI output

### Boundary

This release trains AOP's operational reasoning with explicit rules. It does
not collect live Linux node evidence from Kubernetes nodes yet.

---

## v0.19.0 - Linux Investigation Ladder and Release Memory

Date: 2026-08-08

### Added

- `docs/linux/LINUX_INVESTIGATION_LADDER.md` as the human map for Linux
  troubleshooting inside AOP
- release note for v0.19 explaining the consolidation boundary and next
  correlation direction
- README, roadmap, handover, memory-lane, release-index, and installation
  updates for the v0.19 baseline

### Boundary

This release does not add a new collector or investigator. It consolidates the
Linux troubleshooting order so future Linux, Kubernetes, AWS, dashboard, and
AI work has a visible place in the product story.

---

## v0.18.0 - Linux systemd Service Investigation

Date: 2026-08-08

### Added

- `aop investigate linux service --service <unit>`
- deterministic service investigation using `systemctl status`,
  `systemctl show`, `systemctl cat`, and bounded `journalctl -u` evidence
- findings for start-limit-hit, failed units, non-zero exit status, restart
  policy loops, recent journal errors, and insufficient evidence
- Linux service incident persistence with semantic-memory fallback
- tests for service agent classification, workflow persistence, collection,
  and CLI output

### Safety

Service investigation is read-only. It does not restart, reload, enable,
disable, reset-failed, mask, unmask, edit, or kill service processes.

---

## v0.17.0 - Linux Network and NIC Investigation

Date: 2026-08-08

### Added

- `aop investigate linux network`
- optional `--iface <interface>` scope for NIC-aware network diagnosis
- deterministic findings for interface down, no carrier, interface error/drop
  pressure, missing default route, missing DNS resolver, speed/duplex evidence
  gaps, and insufficient evidence
- Linux network incident persistence with semantic-memory fallback
- tests for network agent classification, workflow persistence, collection,
  and CLI output

### Safety

Network investigation is read-only. It does not bring interfaces up or down,
change routes, alter MTU, modify offload settings, reset drivers, capture
packets, change DNS, or modify firewall state.

---

## v0.16.0 - Linux CPU, Load, and D-State Investigation

Date: 2026-08-08

### Added

- `aop investigate linux cpu`
- deterministic CPU/load investigation workflow
- classification for D-state blocked tasks, I/O pressure behind load, CPU
  saturation, steal-time pressure, high-load/low-CPU ambiguity, and
  insufficient evidence
- CPU/load incident persistence with semantic-memory fallback
- tests for CPU agent classification, workflow persistence, CLI output, and
  CPU evidence collection

### Safety

CPU investigation is read-only. It does not kill processes, change priorities,
restart services, tune kernel parameters, alter cgroup limits, or change cloud
instance capacity.

---

## v0.15.0 - Evidence and Dashboard Data Contracts

Date: 2026-08-08

### Added

- provider-neutral `MetricPoint` and `MetricSeries` contracts
- provider-neutral `AlertSignal` contract
- normalized `EvidenceItem` and `EvidenceTimeline` contracts
- `DashboardPanel` and `DashboardSnapshot` contracts for future UI, reports,
  and graphing
- tests proving timeline ordering, provider-neutral metrics, and dashboard
  snapshots combining metrics, alerts, and evidence

### Boundary

This release does not build the web UI or graph renderer. It creates the typed
contracts that Linux, Kubernetes, AWS, Prometheus, future CloudWatch, reports,
memory, and AI prompt builders can share.

---

## v0.14.2 - Linux NIC and Interface Evidence

Date: 2026-08-08

### Added

- `aop linux nic`
- `aop linux nic --iface <interface>`
- NIC/interface evidence collection from `ip`, `/sys/class/net`, and
  `ethtool`
- link inventory, interface addresses, packet counters, operational state,
  carrier, speed, duplex, link settings, driver/firmware, and driver counters
- interface-name validation before reading sysfs paths
- regression tests for command exposure, JSON output, evidence ordering, and
  unsafe interface rejection

### Safety

NIC evidence collection is read-only. It does not bring interfaces up or down,
change routes, alter MTU, modify offload settings, reset drivers, capture
packets, or change firewall state.

---

## v0.14.1 - Linux Memory and OOM Investigation

Date: 2026-08-08

### Added

- `aop investigate linux memory`
- optional `--pid` cgroup memory evidence for process-scoped investigation
- deterministic Linux memory diagnosis for kernel OOM kills, cgroup OOM
  events, active swap pressure, low `MemAvailable`, cgroup `memory.high`
  pressure, and insufficient evidence
- structured Linux memory incident persistence with semantic-memory fallback
- human-readable and JSON CLI output with `Next:` and `Why:` guidance
- regression tests for memory collection, agent classification, workflow
  persistence, and CLI output

### Safety

Memory investigation is read-only. It does not kill processes, clear cache,
restart services, change cgroup limits, tune sysctl values, or modify swap.

---

## v0.14.0 - Linux Complex Scenario Plans

Date: 2026-08-08

### Added

- `aop linux plan scenario --list`
- `aop linux plan scenario <scenario>`
- structured Linux complex troubleshooting scenario catalog
- human-readable and JSON output for symptoms, likely causes, first safe
  checks, interpretation, common traps, and cross-domain correlations
- aliases for common operator language such as `oom`, `fdisk`, `diskpressure`,
  `listener`, and `d-state`
- regression tests for scenario listing, rendering, alias lookup, JSON output,
  and unknown-scenario handling

### Safety

Scenario plans are read-only. They expose senior troubleshooting order and
interpretation, but they do not execute host commands or remediate systems.

---

## v0.13.0 - Linux Explain and Command Reasoning

Date: 2026-08-07

### Added

- `aop linux explain <command>`
- `aop linux plan disk --path <path>`
- command explanation lookup backed by the Linux argument reasoning catalog
- read-only disk investigation plan with ordered evidence steps,
  interpretations, Kubernetes correlation, and AWS/EBS correlation
- placeholder-aware matching for commands such as `lsof -p 4242` and
  `netstat -plane | grep :3045`
- human-readable and JSON output for command purpose, argument meaning,
  troubleshooting value, risk, incident fit, AOP guidance, and related next
  commands
- `aop investigate linux disk` finding output now includes why the recommended
  next diagnostic check matters
- regression tests for Linux explain CLI behavior

### Safety

`aop linux explain` and `aop linux plan` do not execute the requested
troubleshooting commands. They explain cataloged commands and planned evidence
steps so operators can understand why a command is useful before running it.

---

## v0.12.0 - Linux Disk Incident Intelligence

Date: 2026-06-10

### Added

- `aop investigate linux disk`
- typed disk investigation and finding contracts
- deterministic classification for capacity exhaustion, inode exhaustion,
  deleted-open files, rapid growth, read-only filesystems, storage errors, and
  insufficient evidence
- evidence-based severity, confidence, next checks, and evidence gaps
- Linux-native structured incident memory
- semantic indexing with structured-memory fallback
- regression tests for classification precedence, CLI behavior, orchestration,
  and persistence fallback

### Architecture

Raw collection remains available through `aop linux disk`. The investigation
command adds interpretation and memory without requiring an LLM. General Linux
AI RCA and Kubernetes-to-Linux live correlation remain future work.

---

## v0.11.0 - Ordered Disk Space Investigation

Date: 2026-06-10

### Added

- dedicated `aop linux disk` troubleshooting workflow
- `aop linux space` and `aop linux fs` shortcuts
- filesystem-targeted capacity, type, inode, source, and mount-option checks
- bounded and numerically sorted directory usage
- configurable recent large-file discovery
- deleted-open file evidence
- bounded kernel filesystem and storage-error evidence
- disk command help, manual guidance, and regression tests

### Safety

Disk collection remains on the filesystem backing the selected path and does
not delete, truncate, restart, unmount, repair, or resize anything.

---

## v0.10.0 - Timed Linux Pressure and Cgroup Sampling

Date: 2026-06-10

### Added

- `aop linux internals --interval <seconds>`
- `aop linux cgroups --pid <PID> --interval <seconds>`
- two-snapshot counter deltas and per-second rates
- measured PSI stall percentages from cumulative microsecond counters
- active OOM, swap, direct-reclaim, CPU-throttling, memory-high, and PID-limit
  findings
- before/after cgroup memory gauges
- counter-reset protection
- PID and cgroup-membership change protection

### Interpretation

Snapshot mode reports current gauges and cumulative history. Timed mode proves
which monotonic counters changed during the selected interval. Limits and
gauges are not incorrectly treated as event counters.

---

## v0.9.0 - Linux Internals and Cgroups

Date: 2026-06-10

### Added

- `aop linux internals`
- `aop linux cgroups --pid <PID>`
- typed Linux internals, PSI, finding, membership, and cgroup evidence models
- direct read-only parsing of `/proc` and `/sys/fs/cgroup`
- scheduler load and process-state correlation
- CPU, memory, and I/O pressure stall information
- selected VM reclaim, swap, major-fault, compaction, and OOM counters
- cgroup v1/hybrid detection
- cgroup v2 CPU, memory, I/O, PID, event, and pressure evidence
- deterministic findings for blocked tasks, pressure, throttling, OOM events,
  and PID-limit pressure
- fixture-based Linux virtual-filesystem tests

### Current Boundary

Counters in `/proc` and cgroup stat files are cumulative. This release
captures a safe point-in-time snapshot. Timed sampling and rate calculations
remain future work.

---

## v0.8.1 - Linux and Kubernetes AI Correlation Policy

Date: 2026-06-10

### Added

- founder-authored LinkedIn knowledge source for Linux and Kubernetes
  troubleshooting
- shared cross-domain AI prompt policy
- Kubernetes-to-Linux evidence-gap and correlation requirements
- prompt regression tests for RCA, combined analysis, and remediation

### Changed

- AI must distinguish confirmed evidence from hypotheses
- AI must identify missing Linux node evidence instead of inventing host facts
- AI recommends the next read-only `aop linux` diagnostic when node evidence is
  required but unavailable

---

## v0.8.0 - Native Linux SRE Commands

Date: 2026-06-10

### Added

- native `aop linux` command group
- `health`, `cpu`, `memory`, `disk`, `network`, `processes`, `services`,
  `logs`, `kernel`, `boot`, `security`, and `all` commands
- human-readable and JSON diagnostic output
- bounded shell-free command runner with timeouts
- normalized unavailable, permission, timeout, and command-error evidence
- deterministic load, available-memory, filesystem, and failed-service health
  findings
- preserved original `tshelper` sources with provenance and SHA-256 checksums
- Linux operational expertise blueprint
- Linux CLI and command-runner regression tests

### Safety

Linux commands are read-only. AOP does not restart services, kill processes,
delete files, modify firewalls, unmount filesystems, or clear logs.

### Current Boundary

This release establishes deterministic Linux evidence collection. Advanced
cross-signal correlation, incident memory, AI-assisted RCA, and remediation
guidance remain planned work.

---

## v0.7.0 — Kubernetes SRE Shortcuts

Date: 2026-06-09

### Added

- `aop kb` and `aop k8s` Kubernetes command groups
- health, node, namespace, deployment, service, pod, event, log, and pod
  description commands
- short aliases including `po`, `ev`, `log`, `desc`, `deploy`, and `svc`
- JSON output for inventory commands
- `aop kb inv` shortcut for full AI investigation
- Kubernetes CLI and normalization tests

### Safety

Kubernetes shortcut commands are read-only. Cluster mutation remains outside
the current CLI.

---

## v0.6.0 — Showcase CLI and Workflow Recovery

Date: 2026-06-09

### Added

- installable `aop` command
- `aop health`
- `aop investigate k8s`
- structured memory search command
- JSON and Markdown report output
- offline regression tests

### Fixed

- synchronous LLM provider contract
- Ollama model configuration
- remediation workflow import
- semantic indexing interface
- graceful semantic-memory fallback
- one primary classification per pod
- lazy Kubernetes client initialization

### Architecture Impact

The proven Kubernetes incident-intelligence path is now exposed as a
showcase-ready CLI while remaining advisory and non-destructive.

---

## v0.3.0 — Hardening Phase 2

Date: 2026-05-15

### Added

- centralized runtime settings
- structured logging framework
- Prometheus observability enrichment
- AI RCA resilience
- remediation resilience
- workflow orchestration hardening
- persistence safety

### Changed

- Prometheus metrics moved into incident context engine
- AI runtime config externalized
- Kubernetes signal collection hardened

### Architecture Impact

Prototype evolved into production-engineered platform foundation.
