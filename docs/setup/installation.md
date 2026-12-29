# Install Autonomous Ops Platform

Choose the workflow you want to run first. The offline demos are the quickest
way to check a new installation. Dependency installation needs access to a
Python package index unless you have the packages cached.

| Workflow | What you need after installation |
|---|---|
| Offline investigation demos and tests | The Python environment below |
| Local Linux troubleshooting | A Linux host with the relevant tools and read permissions |
| Kubernetes inspection | A working kubeconfig or in-cluster credentials and permission to read the target resources |
| Live AI investigation | A configured model provider. The default is Ollama. Prometheus adds metrics when configured. |

## Install AOP

Use Git and Python 3.11 or later. The integrated version was tested with
Python 3.12.16 on Linux. On Windows, use a WSL shell for the Linux instructions
or PowerShell for the Python demos. WSL observes its own Linux environment.

### Linux, macOS or WSL

```bash
git clone https://github.com/hemanthkumar-n/autonomous-ops-platform.git
cd autonomous-ops-platform
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

### Windows PowerShell

This example uses the Python 3.12 launcher. Running the virtual environment's
executables directly also works when script activation is disabled.

```powershell
git clone https://github.com/hemanthkumar-n/autonomous-ops-platform.git
Set-Location autonomous-ops-platform
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m pip install -e .
.\venv\Scripts\aop.exe --version
.\venv\Scripts\python.exe -m app.investigation.demo_multi_collector_loop
```

## Verify the installation

Use the repository root and the virtual environment from the previous step.
In PowerShell, use `.\venv\Scripts\python.exe` and `.\venv\Scripts\aop.exe`
in place of `python` and `aop` if the environment is inactive.

```bash
python -m pip check
aop --version
aop --help
python -m app.investigation.demo_autonomous_loop
python -m app.investigation.demo_multi_collector_loop
python -m unittest discover -s tests -q
```

For the 29 December 2026 integration, expect `aop, version 0.43.0` and
287 passing tests. Both demos stop at `rca_candidate` with 85% confidence.
The [investigation guide](../INVESTIGATION_LOOP.md) explains how to inspect
the measurements, reproduce the decision and troubleshoot other stop reasons.

## Optional configuration

The demos work with the defaults. For live integrations, copy
[.env.example](../../.env.example) to `.env` if you have no local configuration.
Keep credentials out of version control. Run these commands in Bash.

```bash
test -f .env || cp .env.example .env
```

| Setting | Default | Purpose |
|---|---|---|
| `LLM_PROVIDER` | `ollama` | Selects the model provider for live reasoning |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local model endpoint |
| `LLM_MODEL_NAME` | `qwen2.5-coder:latest` | Generation model |
| `EMBEDDING_MODEL_NAME` | `nomic-embed-text` | Embeddings for semantic memory |
| `PROMETHEUS_URL` | `http://localhost:9090` | Metrics endpoint |
| `ENABLE_METRICS_ENRICHMENT` | `true` | Enables optional metrics in supported workflows |
| `INCIDENT_HISTORY_DIR` | `data/incidents` | Structured incident history |
| `VECTORSTORE_PATH` | `data/vectorstore/chroma` | Vector store directory |

## Optional live workflows

### Local Linux

Start by previewing the disk plan. The second command runs the filesystem
investigation on the current Linux host and disables incident persistence.

```bash
aop linux plan disk --path /var
aop investigate linux disk --path /var --no-persist
```

Choose a path that exists on your machine. Missing utilities and permission
limits can leave gaps in the result. See the [Linux CLI reference](../LINUX_CLI.md).

### Ollama and Prometheus

If using the default model provider, start your local Ollama service. For a
manual installation run `ollama serve` in another terminal if needed. Download
the models and check your configured endpoints. The commands below use the
default addresses.

```bash
ollama pull qwen2.5-coder:latest
ollama pull nomic-embed-text
curl -fsS http://localhost:11434/api/tags
curl -fsS http://localhost:9090/-/ready
```

`aop health` checks Kubernetes, Prometheus, Ollama and the local vector store
path. It probes all three services even if you only use one. Use
`aop health --strict` when you want an unavailable dependency to return a
nonzero exit code. A successful endpoint check alone does not verify that a
model can generate a response or that a metrics query will return samples.

### Kubernetes inspection

Docker Desktop with Kubernetes enabled is one local option. An existing lab
cluster also works. Confirm the current context and permissions before using
the [Kubernetes shortcuts](../KUBERNETES_CLI.md).

```bash
kubectl config current-context
kubectl cluster-info
kubectl get nodes
aop kb health
aop kb po
aop kb ev
```

### Optional incident lab

The following commands **create resources and intentionally cause failures**.
Use a disposable cluster and a new `ai-lab` namespace. If that namespace already
exists, stop and check its ownership before applying anything. The image pull
example requests a nonexistent image tag. The memory example runs a stress
process above its container memory limit.

```bash
kubectl create namespace ai-lab
kubectl apply -f kubernetes/incidents/imagepull/broken-nginx.yaml
kubectl apply -f kubernetes/incidents/oomkilled/oom-test.yaml
kubectl get pods -n ai-lab
aop kb ev -n ai-lab
```

Allow time for the symptoms to appear. Check the previous termination state
for `OOMKilled`. A pod may show `CrashLoopBackOff` while waiting to restart.

With the selected model available, create a local Markdown report of active
incidents. The report may include workload details. Review it before sharing.
`--no-persist` disables incident-memory writes while `--output` still writes
the report. If the workflow detects no active incident, it exits without
creating a report.

```bash
aop investigate k8s --namespace ai-lab --no-persist \
  --format markdown --output reports/ai-lab-incident.md
```

To exercise incident memory, run `aop investigate k8s --namespace ai-lab`
without `--no-persist` and inspect `aop memory search --namespace ai-lab`.

After the lab, confirm the context again. Remove only the two resources you
created from the sample manifests. These commands leave the namespace intact.

```bash
kubectl config current-context
kubectl delete -f kubernetes/incidents/imagepull/broken-nginx.yaml
kubectl delete -f kubernetes/incidents/oomkilled/oom-test.yaml
```

## Troubleshooting

| Symptom | First check |
|---|---|
| `aop` is missing or shows an older version | Run `python -m pip show autonomous-ops-platform`. Check the editable project location, then run `python -m pip install -e .` from that checkout. |
| A module import fails | Confirm the interpreter with `python -c "import sys; print(sys.executable)"`. Run modules with `python -m` from the repository root. |
| HTTPX reports a missing `socksio` package | If your environment uses a SOCKS proxy, install the optional transport in the same environment with `python -m pip install "httpx[socks]==0.28.1"`. |
| Health shows unavailable dependencies | Check only the live services required for your workflow. The fixture demos run without them. |
| No Kubernetes pods appear | Check `kubectl config current-context`, then `kubectl get pods -n ai-lab` and the account's read permissions. |
| JSON parsing fails | Keep stdout and stderr separate. Logs go to stderr. For example, use `python -m app.investigation.demo_multi_collector_loop --format json \| python -m json.tool`. |

For a component-level check of a configured live lab, use
`python -m app.tools.kubernetes.log_tools`,
`python -m app.tools.kubernetes.event_tools`,
`python -m app.tools.kubernetes.incident_context` or
`python -m app.agents.sre.rca_agent`. These modules can contact external
services. See [the current status](../CURRENT_STATUS.md) for validation scope.
