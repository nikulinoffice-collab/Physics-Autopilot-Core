# PHYSICS-AUTOPILOT — ROADMAP V1.0

Date: 2026-12-17 | Proposed baseline | All implementation requirements NOT STARTED; no acceptance implied.

## 1. Interpretation

P0–P7 refer to delivery gates in MASTER PLAN, not priority ranks. Priority B means release-blocking within the stated scope; S means scaling/extension, required before its own activation. Each row has an acceptance check; a pass requires reproducible evidence, not merely an implementation or README. Evidence must record version/commit, environment, commands, actual results and artifacts. Offline mock results cannot establish native or live service acceptance. Upstream decisions IM-01–IM-32 and test groups T01–T12 are from the unchanged Integration Manifest R1.

## 2. Requirements and acceptance matrix

| ID | Gate | Priority | Requirement | Acceptance evidence | Trace |
|---|---|---|---|---|---|
| R01 | P0 | B | Strict versioned contracts for all lifecycle artifacts | Missing/extra required-invalid fields, invalid enums, NaN and wrong units rejected | IM-01, T04 |
| R02 | P0 | B | Exact artifact and policy identity | Changed byte, metadata, policy or job revision invalidates verdict | IM-29, T04 |
| R03 | P0 | B | Explicit fail-closed state machine | Illegal transitions rejected; UNKNOWN never becomes PASS | IM-08, IM-22, T04 |
| R04 | P0 | B | Scoped release decision and complete mandatory gate coverage | Missing/duplicate/stale report or incorrect reviewer identity denies release | IM-29, T04 |
| R05 | P0 | B | Public feature disabled by default | Default settings, mock and malformed config produce no public call | IM-29, T09 |
| R06 | P0 | B | Zero-cost policy rejects paid/unknown/ineligible routes | Network spy verifies zero outbound calls for blocked routes | IM-05, IM-14, T06 |
| R07 | P0 | B | Budget reservations and uncertain-outcome ledger contract | Concurrent claims cannot oversubscribe mock quota; unknown not refunded | IM-23, IM-32, T06 |
| R08 | P0 | B | Bounded retries and cancellation state | Exhaustion quarantines; cancellation prevents new side effects | IM-03, IM-08, T08 |
| R09 | P0 | B | Queue persistence and fencing interfaces | Offline fake demonstrates replay and stale attempt rejection; native held for P1 | IM-26, T08 |
| R10 | P0 | B | Renderer accepts only declared SceneSpec type | Unrecognized family, raw code and out-of-range values denied | IM-04, IM-11, T05 |
| R11 | P0 | B | Offline fixture suite and artifact provenance | Deterministic fixtures; outputs explicitly marked synthetic; no production credential needed | IM-18, T01, T04 |
| R12 | P0 | B | Source hygiene and dependency/licensing policy | No secrets in repo; license allowlist, notice policy, source provenance and lock procedure documented | IM-06, IM-19, IM-25, T10 |
| R13 | P1 | B | Mobile-only server bootstrap | Owner can deploy through phone browser/SSH; no local computer or Actions | IM-15, IM-31, T12 |
| R14 | P1 | B | Eligible cloud instance and budget guard | Verify actual resource eligibility, billing settings and free-only resource plan | T06, T07 |
| R15 | P1 | B | Pinned native build for selected CPU architecture | Container build, imports, LaTeX/Cairo/FFmpeg and dependency scan on target | IM-15, IM-16, T07 |
| R16 | P1 | B | PostgreSQL durable queue, leases and outbox | Real concurrent claims, lease expiry, crash between stage commit/outbox, stale worker rejected | IM-26, T08 |
| R17 | P1 | B | Immutable per-job artifact store | Atomic write, path traversal/symlink tests, hash verification, no cross-job writes | IM-26, IM-27, T04, T05 |
| R18 | P1 | B | Non-root isolated render worker with no secrets | Network, credential, filesystem escape probes; resource limit and timeout cleanup | IM-04, IM-11, IM-27, T05 |
| R19 | P1 | B | One real non-public reference lesson | Deterministic reviewed fixture to rendered MP4 with actual narration/audio; store media and resource benchmark; no live QA claim | IM-02, IM-12, IM-20, T07 |
| R20 | P1 | B | Deployment and rollback by phone | Pinned release, health checks, rollback of failed deployment with migration plan | IM-15, T12 |
| R21 | P1 | B | Mobile owner authentication and secret management | Invalid user denied, secrets absent from worker and logs, revocation tested | T05, T12 |
| R22 | P2 | B | Live eligible text provider | Real request under verified free account/terms, usage and billing evidence | IM-05, IM-23, IM-32, T06 |
| R23 | P2 | B | Independent eligible review route | Separate reviewer identity and qualified model/capability; unavailable route produces UNKNOWN | IM-13, T01, T06 |
| R24 | P2 | B | Live provider failover and rate handling | 429, outage, expired pricing, exhausted quota and uncertain call handled without paid fallback | IM-23, IM-32, T06 |
| R25 | P2 | B | Curriculum and unique learning objectives | Prerequisite ordering, stable topic identity, materially duplicate topics rejected | IM-25, T10 |
| R26 | P2 | B | Research source provenance and allowed-use register | Unsupported claims and unverified rights block; prompt injection in source cannot control tools | IM-06, IM-13, T01, T10 |
| R27 | P2 | B | Structured script and claim coverage | Each factual claim has source/derivation and assumptions; unverified claims cannot pass | IM-07, IM-13, T01 |
| R28 | P2 | B | Independent scientific critique | Seed false law, omitted assumption, incorrect sign; judge rejects each | IM-13, T01 |
| R29 | P2 | B | Mathematical and dimensional checking | Wrong formula, dimensional mismatch, nonfinite value, unsafe expression fail | IM-17, T01 |
| R30 | P2 | B | Qualified initial physics model family | Independent analytical fixtures and boundary cases; all admitted parameter ranges validated | IM-17, T01 |
| R31 | P2 | B | Pedagogy and originality of lesson plans | Independent objective coverage; superficial rewording blocked | IM-01, IM-25, T10 |
| R32 | P2 | B | Content repair invalidates dependent evidence | Changed claim triggers script and descendant verification; bounded retries | IM-03, IM-08, T01, T04 |
| R33 | P3 | B | Typed storyboard and deterministic scene compiler | Multiple scene types; validate SI parameters, sequence, claims and safe rendering | IM-01, IM-02, T01, T02 |
| R34 | P3 | B | Layout and typography checks | Seed clipped/overlapping formula, malformed TeX, incorrect labels; fail/repair | IM-09, IM-16, IM-24, T02 |
| R35 | P3 | B | Physics-to-visual consistency | Trajectory, vector, axis and displayed value compared to independent reference | IM-17, T01, T02 |
| R36 | P3 | B | Native TTS and voice licensing | Real CPU synthesis; voice/model/license record; pronounce critical terms | IM-12, T03, T07, T10 |
| R37 | P3 | B | ASR comparison against reviewed narration | Wrong spoken unit/number/sign or omitted sentence detected or quarantined | IM-20, T03 |
| R38 | P3 | B | Scene/audio alignment and subtitles | Timings monotonic, sync tolerance calibrated, caption coverage and readability checked | IM-20, IM-21, T03 |
| R39 | P3 | B | FFmpeg editing and final technical audit | Actual full decode, resolution/codecs, audio loudness and black/freeze checks; corrupt media blocked | IM-21, IM-28, T02, T03 |
| R40 | P3 | B | Independent visual model QA | Real approved free vision path, all scene coverage and correct timestamps; missing review fails | IM-10, T02, T06 |
| R41 | P3 | B | Final MP4 scientific/visual/audio QA | Bound independent report on assembled file; wrong displayed formula and spoken number blocked | IM-10, IM-21, IM-29, T01–T04 |
| R42 | P3 | B | Targeted scene/audio repair | Fault injected; regenerate only affected component; final media revalidated and stale QA denied | IM-03, IM-10, T02–T04 |
| R43 | P3 | B | Rights register for all media assets | Missing rights for font, voice, icon or output blocks release | IM-06, IM-12, T10 |
| R44 | P3 | B | Originality audit on final lesson | Near-duplicate video/lesson and low-value variations blocked; independent rubric recorded | IM-25, T10 |
| R45 | P4 | B | Explicit owner and platform permission | Mobile authorization records channel/actions/visibility/caps/expiry; revoked or ambiguous scope denied | IM-30, T09, T12 |
| R46 | P4 | B | Metadata and platform compliance | Accurate title/description, audience designation, required disclosure, policy version and configurable visibility | IM-29, IM-30, T10 |
| R47 | P4 | B | Separate publisher credentials and channel binding | Worker cannot write to YouTube; mismatched channel/token denied | IM-27, IM-30, T05, T09 |
| R48 | P4 | B | Durable private upload intent and session | Authorized real private upload with persisted session and receipt; public blocked | IM-30, T09 |
| R49 | P4 | B | Unknown upload reconciliation | Simulate response lost after success; no second insert; unresolved outcome held | IM-26, IM-30, T09 |
| R50 | P4 | B | Processing, metadata and visibility verification | Failed processing and inconsistent channel/metadata prevent release; status readback evidenced | IM-30, T09 |
| R51 | P4 | B | Public gate service with scope and expiry | Test doubles only for public calls at P4; unauthorized/stale/tampered release blocked | IM-29, T04, T09 |
| R52 | P4 | B | Emergency stop and authorized rollback | Stop blocks new uploads/visibility updates; in-flight ambiguity reconciled; private rollback authorized and tested where possible | IM-30, T09, T12 |
| R53 | P5 | B | Blind defect qualification corpus | At least 30 distinct trial lessons across supported families; independent ground truth and seeded defects | T01–T04, T10, T11 |
| R54 | P5 | B | Qualification metrics and escape criteria | Report per-category confusion matrix, no known critical misses in corpus, coverage gaps and false rejection; no claims of universal correctness | T11 |
| R55 | P5 | B | Live cost/resource and throughput benchmark | Wall time, CPU, peak RSS, storage, requests, retry rate and accepted lessons/day measured | T06, T07, T11 |
| R56 | P5 | B | Crash recovery, disk pressure and concurrency soak | Fault injection and durable resume; no wrong job commit, no unbounded retry or data loss beyond declared targets | T08, T12 |
| R57 | P5 | B | Backup and cloud restore from phone | Restore to clean cloud environment with encrypted backup and documented actual RPO/RTO | T12 |
| R58 | P5 | B | Mobile daily operations and unattended pilot | Proposed 7-day private/offline pilot with no routine owner video approvals; interruptions and maintenance recorded | T11, T12 |
| R59 | P5 | B | Independent security/license/release audit | All critical/high release blockers resolved or scope excluded; policy and evidence checked independently | T04–T12 |
| R60 | P6 | B | Specific public pilot activation | Owner authorization and applicable platform compliance confirmed; all prior gates evidenced; otherwise remain NO-GO | T09, T10, T12 |
| R61 | P6 | B | Limited live release and readback | At most approved cap; real public visibility observed, no unauthorized or duplicate public actions | T09 |
| R62 | P6 | B | Post-publication issue handling | New evidence can halt channel and return affected video to private only if authorized; no automatic deletion | T09, T12 |
| R63 | P7 | S | Distributed independent workers | Two or more qualified workers; measured throughput, lease fencing and no cross-job contamination | IM-02, IM-26, IM-27, T05, T08 |
| R64 | P7 | S | New lesson families and format profiles | Each family/profile passes scoped oracle and media qualification before use | T01–T03, T11 |
| R65 | P7 | S | Additional languages and voices | Native-language scientific/narration review, license and ASR tests; no unreviewed translation | T01, T03, T10 |
| R66 | P7 | S | Permitted analytics ingestion | Read-only official API scopes; consent, refresh/deletion compliance and raw metric fidelity | T10, T12 |
| R67 | P7 | S | Bounded automated strategy optimization | Use only permitted data/metrics; change topics within policy; cannot change limits or QA | T10, T12 |
| R68 | P7 | S | Scale/cost admission control | Load test, independent production/publication caps and no unauthorized charges | T06–T09 |
| R69 | P7 | S | Optional additional channel support | Separate consent, policy/cap and originality evidence; no API quota circumvention | T09, T10 |
| R70 | P7 | S | Continuous drift and incident monitoring | Price/policy/quality degradation triggers pause, requalification or rollback; cannot self-disable gates | T06, T10, T12 |

## 3. Package plan and dependencies

| Change set | Requirement scope | Deliverable / evidence | Depends on |
|---|---|---|---|
| PA-CS-001 | R01–R12 | core foundation; offline test suite; README and CI-independent command; no live credentials | STEP03 baseline |
| PA-CS-002 | R13–R21 | cloud bootstrap, native baseline, reference video and measured resources | CS-001; owner cloud access |
| PA-CS-003 | R22–R32 | real free routes, scientific curriculum/evidence, initial physics families | CS-002; provider accounts |
| PA-CS-004 | R33–R44 | full audiovisual pipeline, final QA, localized repair | CS-003 |
| PA-CS-005 | R45–R52 | mobile consent, private publication and recovery | CS-004; owner Google/YouTube authorization |
| PA-CS-006 | R53–R59 | qualification, native load, independent audit and restore | CS-005 |
| PA-CS-007 | R60–R62 | explicitly authorized bounded public pilot | CS-006; platform and owner approval |
| PA-CS-008 | R63–R70 | qualified scaling and optional expansion | CS-007; scope-specific approvals |

STEP02 T01–T12 retained; all mapped above. No integration task automatically authorizes copying upstream code; ADAPT decisions need license review. No live server or API is provisioned at this stage.

## 4. Concrete first package — PA-CS-001

Suggested minimal repository structure (to create next, not yet implemented):

```text
physics_autopilot/
  core/{contracts,workflow,identity}.py
  ai/{policy,ledger}.py
  media/{scene_spec,renderer_protocol}.py
  release/{gate,policy}.py
  storage/{protocols,in_memory}.py
  tests/{test_contracts,test_workflow,test_budget,test_release,test_scene}.py
  docs/{MASTER_PLAN,ROADMAP,ARCHITECTURE,INTEGRATION_MANIFEST}.md
  pyproject.toml
  README.md
  .gitignore
  .env.example
```

Implement strict types and canonical hashes first; then state transitions and fake ledger/queue; then renderer protocol and release gate; finally adversarial offline tests. In-memory implementations are explicitly test-only; no fake PASS from mock reviewer in production mode. No live API/network call, no automatic public upload, no untrusted generated Python. Use one test command and no GitHub Actions requirement. Acceptance: all R01–R12 offline checks pass with actual logs, coverage of denial paths, file/commit manifest and explicit hold for native persistence, providers and release. Tests may uncover gaps; do not mark accepted until resolved. GitHub repository creation and cloud account setup are external tasks requiring availability/owner account action as applicable.
