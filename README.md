# LFS Aurora

**Experimental core for evidence-driven autonomous AI workflows.**

LFS Aurora is being developed as a self-hosted orchestration platform for local and remote AI models. The public core includes extracted evidence-validation and resource-admission helpers, plus a standalone job-state prototype. It is not yet a complete agent platform or production-ready scheduler.

## What is included

- `evidence_chain.py`: SHA-256 integrity checks that bind a verification record to the model artifact, run identity and verifier version. Stale or modified evidence is rejected.
- `work_evidence.py`: scoped artifact inspection and a basic evidence-record gate. An evidence record is not by itself proof that work was performed.
- `vm_resource_guard.py`: Linux host-memory and vCPU admission checks for laboratory workloads. It does not reserve resources or start virtual machines.
- `job_scheduler.py`: immutable job state transitions, bounded retries, explicit terminal states and versioned JSON snapshots.
- Unit tests for evidence integrity, artifact scope and job lifecycle.

## Run locally

Requires Python 3.9+ on Linux (standard library only). No API keys, model weights, network access or administrator privileges are required for tests.

```sh
python3 -m unittest discover -v
```

## Job lifecycle example

```python
from job_scheduler import Job

job = Job("integration-test", max_retries=1).start()
job = job.fail()  # retryable failure returns it to QUEUED
job = job.start().succeed()
snapshot = job.to_json()
assert Job.from_json(snapshot) == job
```

The caller controls execution and storage. This module does not run commands,
schedule concurrent workers, reserve resources, or provide crash-safe storage.
A restored RUNNING job needs an explicit recovery decision; it is not retried
automatically, avoiding silent duplicate execution.

## Security and limitations

Run records and artifact paths must come from trusted local inputs. SHA-256 integrity checks are not signatures or proof of authorship. The initial helpers are intended for bounded local artifacts, not arbitrary untrusted paths or large files. The deployed Aurora scheduler, model manager, private infrastructure configuration, task journals, credentials and model weights are deliberately excluded.

## Integration roadmap and LFS MCP

LFS MCP is a separate, privately deployed infrastructure control plane for
authorized node operations and project maintenance. It has been used by
an external AI development assistant to inspect the development environment,
run tests and verify repository updates. This does not establish autonomous
tool execution by Aurora itself. The control-plane implementation and
deployment details are not included in this repository.

| Integration | Current status | Intended capability |
| --- | --- | --- |
| LFS MCP | External assistant workflow demonstrated | Scoped infrastructure operations, job status and verified results |
| Gmail | MCP discovery and offline authorization experiments | Authorized search, thread reading and draft preparation |
| Google Drive | MCP discovery and synthetic workspace tests | Authorized file search, document reading and draft editing |
| GitHub | Assisted development and remote commit verification demonstrated | Scoped repository workflows and reviewed publication |

Authenticated Gmail and Drive access from Aurora, autonomous connector
execution and end-to-end authorization are not yet verified. Sending,
sharing and publication require explicit authorization; retrieved content
is untrusted data. The intended architecture separates model intent,
authorization, execution and independent result verification. No credentials,
private endpoints or deployment configuration are distributed here.

## Roadmap

1. Extend the job-state prototype with durable storage, resource limits and a distributed worker interface.
2. Model adapters and explicit operator approval boundaries.
3. Independent review, reproducible verification and durable recovery.
4. Deployment documentation and integration tests.

## License and attribution

MIT. The original Agora copyright and license notice are preserved in LICENSE. The Aurora extensions are part of the LFS Aurora project. Upstream: https://github.com/newo-ether/Agora . This repository is a small extracted core, not the complete upstream project or the complete deployed Aurora system.

### Experimental dialogue context selection

`context_budget.py` selects a contiguous suffix of complete conversation
turns under a caller-supplied rendered-token budget and returns omitted
positions explicitly. It rejects mixed scopes and invalid ordering before
selection. It does not authenticate users, retrieve history, summarize,
or guarantee semantic recall. Independent LFS Aurora implementation,
informed by the general idea of non-destructive context compaction.

`history_recall.py` adds bounded lexical recall of older complete turns,
prioritizing query overlap and then recency, while preserving the newest
turn if it fits. Returned positions identify recalled and omitted turns.
This is not semantic retrieval or a guarantee of correction precedence.

`bounded_recall.py` is an independent bounded retrieval alternative:
explicit page and character limits, recent complete turns, newest-first
lexical candidates, and at most 18 tokenizer calls per selection.
It returns included and omitted positions and rejects oversized recent
context. Synthetic tests do not establish semantic recall or model speed.

### Local model evaluation (2026-12-04)

The bounded recall prototype was exercised with Qwen3-4B-Q4_K_M on
82 synthetic turns, a 2048-token context and 128-token completion reserve.
Three checks passed: corrected port, unchanged color and unknown weight.
Measured prompt tokens matched generation usage in all three cases.
See [evaluation results](evaluations/bounded-recall-qwen3-20261204.json).
This small evaluation does not establish general recall accuracy or speedup.

Optional `followups=True` retains an adjacent explicitly marked correction
with a recalled turn, atomically within the existing budget. This is a
Russian/English lexical heuristic, not semantic reference resolution.
It may omit both turns when the group cannot fit. Six synthetic regression
tests compare the previous behavior and the opt-in mode.
