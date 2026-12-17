# Physics-Autopilot-Core — mandatory development instructions

Status: canonical architecture V3.0 and STEP03 baseline adopted under owner instruction 2026-12-17. Production release remains NO-GO. This file applies to all work in this repository, including work continued in new chats or by new agents.

Before starting any change, read:
1. [Architecture governance](docs/ARCHITECTURE_GOVERNANCE.md).
2. [Master Plan V1.0](docs/baseline/01_MASTER_PLAN_V1.0.md).
3. [Roadmap V1.0](docs/baseline/02_ROADMAP_V1.0.md).
4. [Architecture V3.0](docs/baseline/03_ARCHITECTURE_V3.0.md).
5. [Integration Manifest R1](docs/baseline/04_INTEGRATION_MANIFEST_R1.md).
6. [Baseline checksums](docs/baseline/05_BASELINE_CHECKSUMS.json) and current repository state.

Use the governance document to resolve the later public-core decision and the STEP04 reuse-first sequencing against the historical baseline. The baseline files are immutable historical originals. Do not silently rewrite them, change the product scope, or invent a new roadmap.

## Execution rules

- Every change must identify its Change Set, applicable R01–R70 requirements, relevant IM/T IDs, affected architecture contracts and acceptance evidence. Reuse-first: inspect qualified upstream components before writing equivalent functionality.
- Preserve one canonical implementation per responsibility. Do not import whole upstream stacks without compatibility, provenance, license and security checks. Chalkboard is the leading source-base candidate, not an already qualified or integrated dependency.
- Mobile-only operation; cloud-only production; no personal computer; no production dependence on GitHub Actions. No paid API or infrastructure without separate owner approval.
- The intended steady state has no mandatory human review of individual videos: automated research, script, scientific validation, animation, narration, final-media verification, repair/quarantine and compliant publication. Public release remains disabled until qualified and authorized. If platform rules require a different consent flow, hold rather than bypass it.
- Treat missing, failed, uncertain, expired or mismatched evidence as a blocker. Never weaken scientific QA, release gates, budget enforcement, isolation, credential boundaries or recovery to reach a throughput target.
- Keep secrets, channel-specific strategy, specialized commercial prompts, customer data and production media out of this public repository.
- No autonomous production code/policy changes. No claims of implementation or acceptance without actual evidence. Never confuse mock/offline tests with cloud-native or live API acceptance.
- Run `python3 scripts/verify_architecture.py` before and after each Change Set. Report actual results, unresolved holds, HEAD and next authorized step. Changes to protected architecture require explicit owner approval, an ADR, impact analysis and a versioned successor; see governance.
