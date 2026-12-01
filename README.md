# LFS Aurora

**Experimental core for evidence-driven autonomous AI workflows.**

LFS Aurora is being developed as a self-hosted orchestration platform for local and remote AI models. This initial source release extracts the evidence-validation and resource-admission components from the existing experimental Aurora runtime. It is not yet a standalone agent platform or a production-ready scheduler.

## What is included

- `evidence_chain.py`: SHA-256 integrity checks that bind a verification record to the model artifact, run identity and verifier version. Stale or modified evidence is rejected.
- `work_evidence.py`: scoped artifact inspection and a basic evidence-record gate. An evidence record is not by itself proof that work was performed.
- `vm_resource_guard.py`: Linux host-memory and vCPU admission checks for laboratory workloads. It does not reserve resources or start virtual machines.
- Unit tests for valid, stale and altered verification records, and artifact-scope checks.

## Run locally

Requires Python 3.9+ on Linux (standard library only). No API keys, model weights, network access or administrator privileges are required for tests.

```sh
python3 -m unittest discover -v
```

## Security and limitations

Run records and artifact paths must come from trusted local inputs. SHA-256 integrity checks are not signatures or proof of authorship. The initial helpers are intended for bounded local artifacts, not arbitrary untrusted paths or large files. The deployed Aurora scheduler, model manager, private infrastructure configuration, task journals, credentials and model weights are deliberately excluded.

## Roadmap

1. Portable job scheduler with bounded retries and resource limits.
2. Model adapters and explicit operator approval boundaries.
3. Independent review, reproducible verification and durable recovery.
4. Deployment documentation and integration tests.

## License and attribution

MIT. The original Agora copyright and license notice are preserved in LICENSE. The Aurora extensions are part of the LFS Aurora project. Upstream: https://github.com/newo-ether/Agora . This repository is a small extracted core, not the complete upstream project or the complete deployed Aurora system.
