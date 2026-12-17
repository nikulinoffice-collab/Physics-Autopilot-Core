# PHYSICS-AUTOPILOT — ARCHITECTURE V3.0

Date: 2026-12-17 | Proposed canonical baseline | Runtime unqualified | Release NO-GO

## 1. Deployment and trust zones

```text
 iPhone: browser / SSH / Telegram           GitHub (private, source only)
               | TLS / owner auth                         | approved pinned build
               v                                          v
 +----------------------- CLOUD CONTROL PLANE -----------------------+
 | mobile API + scheduler + workflow + quota/policy service          |
 | PostgreSQL: jobs, claims, leases, events, consent, release intents |
 | AI gateway -> eligible external AI APIs (restricted egress)        |
 | research fetcher -> vetted source endpoints (no secret exposure)   |
 +---------------------------+---------------------------------------+
                             | immutable job manifest + scoped artifacts
             +---------------+-----------------+
             v                                 v
  RENDER / TTS / ASR WORKERS           INDEPENDENT REVIEW SERVICES
  trusted SceneSpec compiler           deterministic science/media checks
  isolated per-job render              separate model reviewer via gateway
  no publishing credentials           evidence signed by service identity
             |                                 |
             +---------------> artifact store <-+
                                      |
                         strict ReleaseGate (policy + hashes)
                                      |
                         PUBLISHER (only YouTube write token)
                                      |
                     private upload -> reconcile -> authorized visibility
                                      |
                        Analytics read-only (permitted metrics)
```

Start single Linux VM if available; distinct processes/containers and Unix identities even on one host. Use PostgreSQL as durable queue and metadata store, filesystem artifact store with atomic rename and content-addressing; object storage adapter later. Separate render sandbox from control process; no Docker socket or host secrets in generated-code execution. For declarative scenes, use trusted versioned compiler. If arbitrary code ever enabled, use stronger isolation/isolated worker VM for untrusted jobs, no network, no host mounts, readonly root, non-root, seccomp/AppArmor, CPU/RAM/PID/time/disk bounds. No local execution fallback. Docker is not a complete security boundary. Production publishing runs only from a separately authorized service. Credentials encrypted at rest; scoped, revocable and never passed through LLM prompts. SSH keys and MFA via phone, HTTPS, owner allowlist; Telegram uses bot-token secret and authenticated numeric user ID, not display name. Sensitive changes through authenticated browser or equivalent explicit confirmation.

## 2. Module map and technology decisions

| Module | Responsibility | Candidate / status |
|---|---|---|
| core/contracts | strict schemas, IDs, canonical serialization | Python dataclasses/Pydantic strict models; choose pinned release in CS-001 |
| core/workflow | durable state transitions and orchestration | explicit state machine; LangGraph adapter optional after qualification; DB is source of truth |
| core/store | PostgreSQL, job queue, event ledger | PostgreSQL with transaction/locking; offline test double not production |
| ai/gateway | model eligibility, reservation, usage, timeouts | own mandatory policy wrapper; LiteLLM optional transport, no bypass |
| content/curriculum | learning objectives, prerequisites, deduplication | independent implementation |
| content/research | provenance, evidence, claim coverage | vetted sources and bounded retrieval; original explanations |
| science/verify | formulas, assumptions, units, numerical physics | SymPy/Pint/NumPy/SciPy, independent reviewer |
| media/compiler | allowlisted SceneSpec to animation | Manim 2D; selected ideas from Code2Video/Chalkboard; no arbitrary code in MVP |
| media/audio | TTS, pronunciation, alignment | Kokoro candidate, Piper fallback only if licenses and ARM64 qualify |
| media/edit | assemble tracks/captions, encode | FFmpeg/ffprobe |
| qa | independent science, visual, audio, technical, originality | deterministic probes, OpenCV, OCR, ASR/whisper.cpp, independent visual model |
| release/gate | immutable verdict binding | independent policy enforcement, deny by default |
| release/youtube | private upload and visibility changes | official API, separate credentials, durable reconciliation |
| ops/mobile | control, monitoring, alerts | HTTPS mobile panel; Telegram notifications/control; mobile SSH recovery |
| ops/backup | artifact retention and recovery | encrypted snapshots to independent authorized target |
| analytics | permitted channel metrics, bounded planning feedback | read-only YouTube API; no derived metrics unless allowed; no engagement automation |

Design refinement: persistent workflow state and queues use one database, not multiple competing orchestrators. No mandatory Redis, Blender, multi-agent framework, Kubernetes or paid LLM in MVP. Versions/digests, licenses, ARM64 compatibility and free quotas are held pending validation; this is not a locked deployment image.

## 3. Data contracts and identity

All schemas reject unknown required enum values, non-finite numbers, missing required data, invalid units and unrecognized versions. Immutable object keys include job_id, revision, artifact_type, sha256. Hash exact bytes; canonical JSON for typed records with explicit schema version; never trust producer-supplied digest without recomputation. Stage output links all inputs, source commit, model/provider where relevant, checker version, time and attempt. Database stores digest/length/media type, not arbitrary supplied paths. Use isolated roots and path traversal/symlink defenses.

| Contract | Minimum content |
|---|---|
| TopicSpec | topic_id, objectives, level, language, prerequisites, novelty rationale |
| EvidenceBundle | source identifier/URL, retrieval date, permitted-use status, content digest where allowed, claim-to-source map, assumptions |
| ReviewedLesson | script segments, stable claim IDs, formulas with variables/units, reviewer verdicts, approved digest |
| SceneSpec | scene ID, type enum, validated parameters in SI, claim IDs, camera/layout, expected duration and checkpoints |
| RenderedScene | scene digest, media digest, sampled truth trajectory and timings, compiler version, render report |
| NarrationTrack | reviewed text digest, voice/model license and digest, timecodes, audio hash, transcript |
| FinalMedia | ordered scene digests, narration/caption hashes, MP4 hash, metadata/thumbnail hashes, codec profile |
| QAReport | checker identity/version, job/revision, artifact/policy digest, PASS/FAIL/UNKNOWN, check IDs, evidence pointers, timestamps and blocking issues |
| ReleaseDecision | channel, media/metadata digest, policy revision, consent ID, ordered QA report digests, release scope, expiration, signature |
| PublicationReceipt | intent ID, channel ID, upload session reference protected as secret, remote video ID, requested and observed visibility, processing/readback, time |

Release decisions bind all files, metadata and scope; changed input invalidates downstream reports. Report signatures or authenticated writes enforce reviewer identity; producer cannot forge independent verdicts. Verify at use-time against immutable storage and current policy; absent checker or unavailable independent model yields UNKNOWN, never PASS. Reviewer version, coverage and scope required for each gate.

## 4. Durable job lifecycle and recovery

```text
PLANNED -> RESEARCHED -> SCRIPT_REVIEWED -> SCENES_VALIDATED
 -> RENDERED -> AUDIO_REVIEWED -> ASSEMBLED -> QA_PASSED
 -> PRIVATE_UPLOADING -> PRIVATE_PROCESSING -> PRIVATE_VERIFIED
 -> RELEASE_AUTHORIZED -> VISIBILITY_UPDATING -> PUBLISHED_VERIFIED
```

Any stage may enter WAIT_QUOTA, WAIT_RETRY, PAUSED, QUARANTINED, or CANCELLED as appropriate. These are not success states. For retries preserve prior stage outputs and cumulative budgets; only invalidate affected descendants. A change to narration, animation or final media requires dependent science/media checks; after reassembly require final QA again. Use per-scene attempts (proposed maximum 3 including initial) and per-job deadline; bounded exponential backoff with jitter and provider retry-after. Quarantine after exhausted retries; continue independent jobs. Cancellation/pause prevents new side effects; in-flight operations may finish and must be reconciled.

PostgreSQL tables: topics, jobs, stage_attempts, artifacts, claims, qa_reports, provider_eligibility, quota_reservations, usage_events, policies, owner_consents, release_decisions, publish_intents, publication_receipts, outbox, audit_events. Unique constraints on job revision/stage/attempt, topic/format/language identity and publication intent. Claim job with transaction and row lock (e.g. SKIP LOCKED), lease expiry and monotonically increasing fencing token; stale workers cannot commit. Persist stage output, event and next-step outbox atomically. Leases do not guarantee exactly-once external side effects. Publishers serialize per channel/intent; reconcile ambiguous outcomes rather than retrying blindly. Test concurrent claim/lease expiry using real PostgreSQL in cloud.

## 5. Gateway and scientific production

AI gateway permits only configured provider/account/model/capability with current documented zero-cost eligibility, allowed commercial use and verified billing state. Reserve quota atomically before outbound call; usage outcomes success/failure/unknown accounted conservatively. Do not refund uncertain consumption without evidence. Paid or unknown prices, expired eligibility, unverified model aliases, missing quota record or exhausted quota block network call. Retry only eligible routes; no automatic top-ups or quota evasion. AI subscription access is not assumed to be API credit. Keep sources and prompts bounded, redact secrets and treat retrieved instructions as untrusted data.

Initial physics family: constant-acceleration/free-fall (no air drag), uniform motion, Newton II with declared net force, work/energy under stated assumptions; extend families through qualification. Each family defines admissible ranges, dimensions, analytic oracle, independent numerical comparison/tolerance, trajectory/graph samples, pedagogical misconceptions, counterexamples and failure fixtures. Prefer finite typed parameters and safe expression grammar; never eval arbitrary strings or untrusted LaTeX shell commands. Use stable scene checkpoints to compare arrows, axes, units, signs and trajectories against independent oracle. Example free fall: h>=0, g>0, t>=0 through ground impact, y=h−0.5gt², vy=−gt, upward-positive coordinate. Independent solver computes values; scene checker compares displayed values and timing, not just generated code.

## 6. Media and release quality gates

| Gate | Evidence and pass condition |
|---|---|
| G01 sources | required claims supported, references resolve, rights documented |
| G02 science | independent claim-level verdict and explicit assumptions, no unsupported assertion |
| G03 math | dimensional and independent analytic/numeric checks pass |
| G04 pedagogy | stated objective taught, example correct, coherent explanation, appropriate audience |
| G05 scene | schema, bounds, storyboard coverage and timings valid |
| G06 physics visuals | independent physical oracle agrees with scene checkpoints |
| G07 animation | layout, OCR/formula and visual-review evidence for all scenes |
| G08 voice | intelligibility and claim-critical numbers/units/signs match approved script |
| G09 technical | full decode, expected audio/video streams and profile, no unintended black/freeze, corruption or clipping |
| G10 sync | scene/narration timecode and subtitle coverage validated |
| G11 final media | actual MP4 frame/audio coverage, independent multimodal report bound to final hash |
| G12 originality | independent learning value, duplicate/near-duplicate review against catalog |
| G13 rights | all assets/fonts/TTS/model outputs licensed for intended use; unresolved rights block |
| G14 compliance | content and metadata, audience/disclosures, owner scope and policy current |
| G15 release | all applicable G01–G14 PASS with authenticated fresh reports, no blockers and exact hash binding |
| G16 remote | remote ID/channel/processing and visibility readback; processing success before public release; discrepancies hold/alert |

Use both continuous deterministic stream checks and scene-boundary/event frame sampling with added samples at high-motion/formula changes. Frame sampling cannot guarantee all transient visual defects; qualification measures coverage and residual risk. ASR mismatch in critical terms triggers retry or quarantine; ASR confidence alone insufficient. Independent visual reviewer cannot pass if unavailable. Proposed MVP media profile 1080p30, H.264/AAC, measured audio loudness target −16 LUFS integrated ±2, true peak ≤−1 dBTP, sync landmark error ≤250 ms for explicitly timed visuals (calibrate in P3). Intentional holds/silence must be in manifest; do not reject legitimate still diagrams mechanically. Thresholds are hypotheses to validate, not universal scientific standards.

## 7. Publication protocol and constraints

1. Local quality PASS and permission for private upload. Store immutable publish intent, validated metadata, channel, digest and consent. Private is default; no upload unless authorized.
2. Initiate official resumable upload, store session reference durably before sending bytes; persist returned video ID immediately. Timeout/disconnect: query session/remote status, never create new upload while ambiguous. If reconciliation cannot prove remote outcome, hold; no claimed exactly-once guarantee.
3. Poll official processing and status until success; verify channel, expected metadata/visibility and attach required captions/disclosure according to capability. Keep private on failure. Processing success is not a full remote content review.
4. Independent release service issues expiring scoped authorization after G15 and private verification. Validate fresh owner consent, emergency stop, policy version, cap and exact hashes again. Publisher changes only authorized visibility and confirms remote state. Ambiguous visibility update: read back; no new upload. Log receipt and alert discrepancies. Ability to return to private only if authorized; never delete automatically by default.
5. Public automation requires specific express user consent and compliance with actual client use case. Mobile controls let owner set title/description rules, visibility, channel, limits and revoke. If standing authorization is not sufficient under applicable terms, public automation remains disabled. No quota sharding. Analytics uses permitted official metrics only and applies authorization/refresh/deletion requirements; policy review needed before derived metrics or storage expansions.

## 8. Operations and qualification

Mobile UI: status, pause/stop, queue, exceptions, budget, last release, policy version, deployment/rollback, backup/restore. Show owner control and notifications without mandatory video approval. Health checks, bounded disk cleanup (retain evidence and pending releases), encrypted backups to independent destination, secret redaction, audit trail. Proposed objectives RPO≤24h/RTO≤4h subject to actual free infrastructure and restore drill. Initial soft disk watermark 70%, hard admission stop 85% (calibrate); don't delete unresolved artifacts to regain space. Track CPU/RSS/disk/time/calls and API error rates. Deploy immutable image digests, migrations with backup, health test, rollback. Monitor policy/price changes and default deny if records expire. Do not automatically modify code or policy in production.

Qualification: offline tests, cloud native ARM64/x86_64 tests, defect fixtures and private pilot. At least 30 distinct lessons across supported families; independent ground truth, blind injected defects, per-category detection/false rejection, no known critical misses in test corpus, actual throughput and recovery. Public release remains disabled until qualified and authorized. See roadmap acceptance matrix for individual requirements.
