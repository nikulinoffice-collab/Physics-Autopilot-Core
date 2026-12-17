# PHYSICS-AUTOPILOT — MASTER PLAN V1.0

Date: 2026-12-17 | Baseline: STEP02 R1 | Status: PROPOSED BASELINE / DEVELOPMENT ONLY / PUBLIC RELEASE NO-GO

## 1. Mission and boundaries

Build a mobile-operated, cloud-only system that produces original, scientifically grounded physics lessons continuously, autonomously researches, writes, verifies, animates, narrates, edits, repairs and publishes them when qualified and authorized. The owner does not review individual lessons in normal operation. Autonomous public release is a target conditional on platform rules and demonstrated system capability, not a guarantee of monetization, accuracy or availability.

Mandatory owner constraints: no personal computer; no routine manual video approval; independent final QA; mass production; phone-only setup/operations. Carry forward zero-cost-first, no paid AI calls or paid infrastructure without separate owner approval, no GitHub Actions production dependence, cloud portability, durable recovery and fail-closed publication. The owner retains initial account setup, specific express publication authorization, account recovery, budget/policy approval and emergency stop. No credentials in chat, git, rendering workers or logs.

## 2. Scope and product increments

| Increment | Deliverable | Explicit exclusions |
|---|---|---|
| I0 | Offline core, typed contracts, policy/ledger/queue, test harness | Live AI, media generation, publishing |
| I1 | One cloud-generated complete mechanics lesson, no public upload | Broad physics coverage, 3D, multilingual |
| I2 | Autonomous private pilot; scientific/visual/audio QA, repair and reconciliation | Public release, throughput promises |
| I3 | Qualified limited public operation on authorized channel | Unbounded publishing, automatic spending, unattended policy/code modification |
| I4 | Scale workers, lesson families, languages and analytics within platform limits | Generic template spam, artificial engagement, quota circumvention |

Proposed MVP defaults (not owner-approved or measured): English; high-school/intro university mechanics; 3–8 minute lessons, 1080p 30 fps landscape; original diagrams, no external footage/music; one render worker; one channel. Initial public pilot cap 1/day if explicitly authorized; increase only after quality and policy evidence. Shorts, other languages and higher production rates are later profiles. Keep production and publication budgets independent. MVP does not require open-ended Python generation or 3D.

## 3. Execution sequence and deliverable gates

| Gate | Package | Exit condition |
|---|---|---|
| P0 | CS-001 core | Strict contract/state/ledger/gate tests pass; public capability disabled |
| P1 | CS-002 cloud baseline | Real ARM64 or x86_64 build from phone, complete non-public physics lesson with local deterministic assets and measured resources |
| P2 | CS-003 provider/science | At least one real free text path and independent qualified verifier path; evidence, physics models, quotas and license checks |
| P3 | CS-004 media/QA | Native render/TTS/ASR; full media QA and bounded targeted repair; seeded defects blocked |
| P4 | CS-005 release | Authorized private upload, resumable receipt, crash/unknown reconciliation; policy and owner controls verified |
| P5 | CS-006 pilot qualification | At least 30 distinct trial lessons; independent labeled acceptance suite; defect and recovery evidence; mobile-only deployment/restore |
| P6 | CS-007 public pilot | Owner approves specific release scope, applicable API compliance confirmed, all blocking gates pass, limited publication with rollback |
| P7 | CS-008 scaling | Proven capacity per worker, conservative queue bounds, validated content diversity, permitted analytics and measured costs |

Dependencies: P0 → P1 → P2 → P3 → P4 → P5 → P6 → P7. Source work can proceed in parallel where contracts are frozen; native acceptance cannot be substituted by mocks. Each increment has a version, source commit, dependency lock, artifact hashes, test results and outstanding holds. A failed gate does not invalidate already accepted unrelated functionality but blocks dependent release.

## 4. Decision rights and evidence

Owner approves channel/audience/visibility, schedules and caps, service accounts and any spend, public activation, scope extension and safety policy changes. Agents may choose topics, approved scene components, narration wording, retry strategy and bounded scheduling within that policy. They cannot change policy thresholds, grant credentials, deploy unreviewed code, modify budgets or manipulate engagement. Reviewer identities are separate from producer identities; deterministic checks and independent evidence complement LLM review. No self-certifying producer.

Change control: proposal → requirement and threat impact → isolated branch → tests → evidence review → versioned commit → signed/approved deployment → rollback plan. No production self-modification. External source reuse requires file-specific license and notices, dependency review and native qualification. No source from Tech Viz Bot copied unless a suitable license is established. STEP02 manifest remains a design reference, not accepted executable code.

## 5. Production economics and capacity

Start with free cloud capacity if available; current OCI A1 documentation gives an Always Free equivalent of 2 OCPU / 12 GB. No free capacity or uptime guaranteed. If unavailable, pause cloud deployment or request explicit approval for a priced alternative. Never exploit trial credits, create accounts for quota evasion or rely on GitHub Actions for rendering. Cloud budget alerts alone are not a hard cap; use eligible free-only resources and enforce provisioned-resource allowlists, with billing/account controls where available.

Measure per lesson: successful renders, attempts, elapsed and CPU seconds, peak memory, bytes stored, AI calls/tokens by provider, actual spend, QA failure/repair rates, time to publication. Capacity bound per day = min(render capacity, eligible AI quota / measured requests per accepted lesson, storage/egress budget, queue and release policy caps); allow retries and operational headroom. Example (not benchmark): 50 eligible requests/day and 10 requests/lesson yields at most 5 lessons before failures; 20-minute worker occupancy at 70% utilization gives ~50 render slots/day on one worker, not 50 verified lessons. Do not promise 5–50/day before real measurements.

## 6. Risks and controls

| Risk | Control | Residual risk |
|---|---|---|
| False scientific approval | source-linked claims, independent reviewer, deterministic physics tests, adversarial fixtures | correlated models and gaps in coverage |
| Defective video | media-hash QA, frame and scene checks, ASR and numerical comparison | sampled vision may miss transient defects |
| Repetitive AI content / monetization | unique learning goals, examples and explanation, cross-catalog review, release cap | YouTube decides eligibility; no guarantee |
| Platform permission or policy change | versioned compliance register; specific consent; stop on ambiguity | public automation may be disallowed for particular use case |
| Provider charges / outages | free-only credentials and verified price allowlist, ledger, circuit breaker | free quota and commercial terms change |
| ARM64 dependency failure | real image builds, x86_64 alternative only after cost approval | native TTS/ASR performance uncertain |
| Worker compromise | declarative compiler, isolated worker, minimal credentials, sandbox tests | shared-kernel residual risk |
| Server loss | independent encrypted backup and tested restore | free tier may not meet recovery objectives |
| Duplicate or ambiguous upload | durable publication intent, resumable session, reconcile or hold | unresolved remote status may need operator intervention |

## 7. Release decision

Public release remains NO-GO until P0–P5 have evidence and P6 owner/platform authorization is established. If a necessary platform condition requires per-video authorization, do not bypass it: maintain private/offline production and revisit the release design. A machine QA PASS alone does not grant platform permission. Initial operating objectives: zero known critical escapes, zero unapproved spend, zero duplicate public releases in qualification, zero routine owner steps after authorization. These are acceptance targets, not claims about future performance.

## 8. Source register (checked 2026-12-17 for policy and cloud constraints)

- YouTube API developer policies (specific express consent, authorization, data retention and no abusive automation): https://developers.google.com/youtube/terms/developer-policies
- Required minimum functionality (metadata and privacy controls): https://developers.google.com/youtube/terms/required-minimum-functionality
- API quota and audit: https://developers.google.com/youtube/data/guides/quota_and_compliance_audits
- Monetization: https://support.google.com/youtube/answer/1311392
- Oracle Free Tier: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm
- External implementation references: 04_INTEGRATION_MANIFEST_R1.md. Recheck mutable external rules before live use.

Next authorized design package: PA-CS-001. Repository not provisioned, cloud not deployed and public publishing not enabled in STEP03.
