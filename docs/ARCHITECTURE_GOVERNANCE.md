# Architecture governance — PA-ADR-0001

**Effective baseline:** ARCHITECTURE V3.0 / MASTER PLAN V1.0 / ROADMAP V1.0 / INTEGRATION MANIFEST R1  
**Adoption date:** 2026-12-17  
**Design status:** canonical for implementation; candidate dependencies not yet qualified.  
**Release status:** NO-GO. This decision is not authorization to publish videos, provision paid services or disclose private business logic.

## 1. Source of truth and continuity

The four files in [baseline/](baseline/) are the preserved STEP03 documents. Their checksums are recorded in [05_BASELINE_CHECKSUMS.json](baseline/05_BASELINE_CHECKSUMS.json). The original wording and historical status fields are intentionally retained. This ADR records the later owner decisions and is the authoritative interpretation where those decisions conflict with the historical drafts. The repository is the durable reference across chats and agents. No replacement roadmap or architecture without explicit owner approval.

## 2. Binding decisions and invariants

| ID | Binding decision |
|---|---|
| A01 | Mobile-only control and maintenance from a phone; cloud-only compute and unattended execution independent of phone connectivity. |
| A02 | Open-source-first/custom core. Qualify, adapt and integrate existing components before reimplementing; one canonical implementation per responsibility. |
| A03 | Public Core + private business logic and separate protected runtime secrets. GitHub stores source and supports CI only, not production rendering or a 24/7 compute backend. |
| A04 | Initial authorized AI and cloud budget is zero; paid/unknown-cost operations blocked until separate owner authorization. No automatic top-ups or quota circumvention. |
| A05 | Cloud portability: Linux/container deployment, CPU-first MVP, durable workers; OCI free tier is a candidate, not a guaranteed resource or binding vendor. |
| A06 | Explicit durable state machine + PostgreSQL source of truth and queue; optional LangGraph adapter; optional LiteLLM transport behind mandatory policy/ledger; no parallel competing orchestrators. |
| A07 | Autonomous curriculum, evidence-backed research, script, independent physics/math review, storyboard, render, voice, subtitles, edit, final-media QA, repair, release, analytics. |
| A08 | Trusted declarative SceneSpec compiler and deterministic physics models first; no arbitrary generated Python in MVP; isolate native workers with no secrets or unnecessary network. |
| A09 | Independent QA with evidence tied to exact artifact and policy digests; checks G01–G16 retain their baseline scope. No producer self-certification. Fail/unknown/missing/expired/mismatched evidence never grants release. |
| A10 | Bounded targeted repair, durable checkpoints, retry/quota accounting, quarantine after exhausted attempts; no blind external retries or duplicate uploads. |
| A11 | No routine per-video human approval in the intended operating model. Owner retains authorization, budget, emergency stop and exceptional account recovery. Publish only after qualification and confirmed platform permissions/consent. |
| A12 | Private upload first, processing verification, separate release authorization, public visibility only when permitted, remote readback and reconciliation. Public publishing OFF by default. |
| A13 | Mass production by measured capacity and horizontal scaling, not repetitive template spam. Educational value, originality, rights, accuracy and compliance take priority over counts. |
| A14 | Strict release qualification: real cloud/native evidence, injected defects, at least 30 distinct trial lessons and proposed seven-day unattended pilot per baseline; no unverified throughput or monetization claims. |
| A15 | Authenticated phone control, revocable credentials, isolated publisher, audit trail, tested backup/restore and rollback; no unattended code or critical policy self-modification. |

## 3. Canonical component boundaries

Control plane: mobile interface / scheduler / durable orchestration / queue / database / budget manager.
AI gateway: provider adapters, allowlist, quota reservations, cost validation, bounded failover.
Science plane: curriculum, research provenance, reviewed claims, math/units/numerical oracles, independent scientific critic.
Media plane: storyboard and SceneSpec, trusted Manim compiler, isolated render, licensed TTS, ASR/alignment, FFmpeg assembly.
Independent review: deterministic and multimodal final artifact QA, scientific verification, originality, licensing and compliance; bounded repair and quarantine.
Release plane: separate gate and authorized publisher, private processing and visibility reconciliation, permitted analytics and bounded optimization.

The eight architectural layers in V3.0 and their contracts remain normative. MVP technology candidates: Python, PostgreSQL, Docker/Linux, Manim, NumPy/SciPy, SymPy, Pint, Kokoro/Piper, Whisper.cpp, FFmpeg, OpenCV/OCR, visual LLM, mobile HTTPS/Telegram and official YouTube APIs. Dependency versions, licenses, ARM64 compatibility and free quotas are validation items, not already-proven guarantees. Redis, Kubernetes, Blender and competing orchestration stacks are not mandatory MVP dependencies.

## 4. Reuse-first decision and next authorized work

The STEP03 plan assumed a private source repository. The subsequent owner decision established this public Core repository; private business logic remains separate and is not published here. The private companion repository has not been provisioned.

Before implementing PA-CS-001, perform STEP04 Open-Source Core Integration: qualify Chalkboard as potential base, compare overlapping components from Code2Video, Math-To-Manim and EduMotion, audit exact upstream revisions/licenses/dependencies, define the minimal unified source layout, validate native compatibility and security, then integrate only accepted modules. Use Tech Viz Bot as a design reference only unless an appropriate license is established. Preserve upstream notices and provenance for copied source. No source imports are approved merely by listing a candidate. The earlier 85% reuse estimate is a target, not a measured result or acceptance gate.

STEP04 is a preparatory implementation activity, not a replacement for the existing R01–R70 roadmap or PA-CS-001–008. Existing acceptance gates and dependency order remain unchanged. After preparation, proceed with PA-CS-001 for R01–R12, then subsequent gates as evidence permits. Keep status distinct from baseline historical records.

## 5. Architecture change control

Protected paths: AGENTS.md, this governance document, docs/baseline/**, scripts/verify_architecture.py and any architecture-guard CI workflow. Do not overwrite or delete the original baseline. Ordinary implementation must conform to it. A necessary departure requires:
1. An ADR identifying the reason, alternatives, specific affected A/R/IM/T IDs and contract changes.
2. Compatibility, security, license, budget, autonomy, deployment and release impact analysis; migration/rollback and updated tests.
3. Explicit owner approval of the concrete change before treating it as canonical. Do not infer consent from a general request to continue implementation.
4. A versioned successor document and checksum manifest, supersession record, reviewed commit and regression/qualification evidence. Retain the old baseline for audit.

CI/checksums are drift detection, not a substitute for review or branch protection; an authorized maintainer can change repository contents. Require protected main and reviewed changes through GitHub rulesets where available; do not claim these settings are active without readback. The owner retains final approval rights.

## 6. Required handover per Change Set

Record source HEAD, requirement mapping, upstream provenance, files/modules changed, actual tests and evidence, acceptance scope, unresolved holds, deviations (none or approved ADR), and next step. A new chat must resume from the repository and latest accepted evidence rather than reconstruct a new project from memory.

**Current checkpoint at adoption:** repository initialized; STEP01–03 design work completed with targeted rather than exhaustive upstream audit; STEP04 not implemented; no cloud deployment, native video production, source integration, live AI, YouTube authorization or production release verified.
