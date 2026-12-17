# Physics-Autopilot-Core

Public core of a proposed autonomous, cloud-native educational physics video production system. Phone-only management, open-source-first integration, independent scientific and final-media QA, fail-closed release, and zero-cost-first operation.

## Canonical project baseline

- [Architecture governance / ADR-0001](docs/ARCHITECTURE_GOVERNANCE.md) — binding decisions and change control.
- [Architecture V3.0](docs/baseline/03_ARCHITECTURE_V3.0.md)
- [Master Plan V1.0](docs/baseline/01_MASTER_PLAN_V1.0.md)
- [Roadmap V1.0](docs/baseline/02_ROADMAP_V1.0.md)
- [Integration Manifest R1](docs/baseline/04_INTEGRATION_MANIFEST_R1.md)
- [Baseline checksums](docs/baseline/05_BASELINE_CHECKSUMS.json)
- [Mandatory agent instructions](AGENTS.md)

Verify the preserved baseline with `python3 scripts/verify_architecture.py`. No silent architecture changes; use the documented ADR and owner approval process. This public repository contains generic core architecture, not private commercial strategy or runtime credentials.

## Implementation checkpoint — STEP04 / PA-CS-001

- [Selective upstream integration](docs/STEP04_INTEGRATION_R1.md): five attributed MIT source fragments from four repositories, integrated through bounded adapters; no whole-repository fork.
- [PA-CS-001 offline core](docs/PA-CS-001_R1.md): R01–R12 implemented for synthetic/offline scope only.
- [R2 evidence and handover](docs/checkpoints/STEP04_PA_CS_001_R2.md): 35 tests passed on each of AMD64 and ARM64, Python 3.12.3, source commit and CI evidence recorded.
- [Native compatibility probe](qualification/native/README.md): separate CI-only candidate, not a production dependency lock; [run 50041225274](https://github.com/nikulinoffice-collab/Physics-Autopilot-Core/actions/runs/50041225274).
- Run offline tests with `python3 -m unittest discover -s tests -v`; no third-party packages or credentials needed for P0.

**Next gate:** P1 actual mobile-operated cloud bootstrap and one non-public reference lesson, after residual native/rights/security qualification. No production cloud deployment or real publication accepted. Public publication is **NO-GO**.

## P1 qualification checkpoint

[PA-CS-002](docs/PA-CS-002_R1.md) adds real PostgreSQL, job artifacts, isolated Manim/eSpeak reference render and phone-only qualification controls. [CI evidence and outstanding holds](docs/checkpoints/PA_CS_002_R1_R2.md). Actual OCI instance and owner SSH/billing acceptance remain pending; public release NO-GO.
