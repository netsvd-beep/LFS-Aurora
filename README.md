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

## Roadmap

1. Extend the job-state prototype with durable storage, resource limits and a distributed worker interface.
2. Model adapters and explicit operator approval boundaries.
3. Independent review, reproducible verification and durable recovery.
4. Deployment documentation and integration tests.

## License and attribution

MIT. The original Agora copyright and license notice are preserved in LICENSE. The Aurora extensions are part of the LFS Aurora project. Upstream: https://github.com/newo-ether/Agora . This repository is a small extracted core, not the complete upstream project or the complete deployed Aurora system.

## Hosting for Good infrastructure plan

LFS Aurora is an early-stage, maintainer-led open-source project under the MIT License. It is not a registered non-profit, and this application is made under the program's open-source project eligibility. The public repository contains a small experimental core; it does not represent the complete deployed Aurora system.

A modest Debian VPS would provide a separate, persistent staging host for developing and evaluating the public Aurora components. The initial plan is to use it for reproducible integration and smoke checks, a minimal health/status endpoint, and a small contributor-facing demonstration as the service becomes ready. The first deployment would use sanitized test inputs and would not host private task journals, credentials, user data, or model weights. The project is not production-ready, and no existing public user count or uptime record is claimed.

Requested baseline: 2 vCPU, 4 GB RAM, 50 GB SSD, Debian, and one public IPv4 address; IPv6 is preferred when available. The CPU and memory are intended for the lightweight orchestration and test services, not model inference. A public address is needed for remote administration and externally reachable HTTPS checks. The project can begin with IPv4 if IPv6 is unavailable.

The public core currently has 21 standard-library unit tests and no deployment installer. A VPS would support the next development step: repeatable deployment, externally verifiable checks, and documented results. The project will report progress during annual renewal review.
