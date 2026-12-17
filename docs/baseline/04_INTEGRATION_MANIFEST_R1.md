# Physics-Autopilot — STEP 02 Integration Manifest

Audit ID: PA-20261217-STEP02-R1 | Date: 2026-12-17
Status: targeted static source review; integration and execution NOT STARTED; production NO-GO.

## 1. Scope and immutable source references

All five default-branch commit identifiers were obtained via GitHub. Selected source files were inspected at those refs. No upstream code was copied, installed or executed. Dependency/CVE audit, license notices for transitive dependencies/assets, ARM64 and live API tests are pending. The decisions below are design decisions, not acceptance of upstream code.

| Key | Repository | Commit | License status |
|---|---|---|---|
| C2V | https://github.com/showlab/Code2Video | 637509294e936b231d220bb555cf74eeedcb9dfd | MIT indicated; third-party assets excluded |
| CB | https://github.com/nicglazkov/Chalkboard | 85fd690f52a6c9f605ba8e55087813864cb29cfc | MIT indicated |
| M2M | https://github.com/HarleyCoops/Math-To-Manim | 45fedd8542cac21e04b5f17d3e7b4ea885432737 | MIT indicated |
| EM | https://github.com/Ankitchopradk/Automated_educational_video_generator | d1feaca80e3bbae3d36c4f3ef3db4038104f99b4 | MIT indicated; external Manim MCP dependency not audited |
| TV | https://github.com/datqg0/Auto-Creat-Video-Ai-WorkFlow | 5639f459a8c95e7673098be3b50c751e8f16e131 | No license identified in inspected root/tree; no code reuse authorized |

Source path references below resolve as https://github.com/{repository}/blob/{commit}/{path}.
ADAPT = candidate for selective licensed reuse after tests; REIMPLEMENT = implement independently from requirements; REFERENCE = design reference only; REJECT = do not adopt; all are pending implementation.

## 2. Component-level decisions

| ID | Source / symbol | Decision | Target subsystem / required change |
|---|---|---|---|
| IM-01 | C2V `src/agent.py` `TeachingVideoAgent.generate_outline`, `generate_storyboard` | ADAPT | Typed educational plan; claim references and prerequisites |
| IM-02 | C2V `src/agent.py` `generate_section_code`, `render_all_sections`, `merge_videos` | ADAPT | Scene-level workers, bounded concurrency, verified completeness |
| IM-03 | C2V `src/scope_refine.py` `ManimCodeErrorAnalyzer`, `ScopeRefineFixer` | ADAPT | Localized repair; execute all dry runs in isolation |
| IM-04 | C2V `src/agent.py` `debug_and_fix_code` L356–400 | REJECT runtime | Direct subprocess inherits environment; replace with isolated renderer |
| IM-05 | C2V `src/gpt_request.py` request functions | REJECT | Central zero-cost gateway, no duplicated provider SDKs |
| IM-06 | C2V `src/external_assets.py` `SmartSVGDownloader` | REJECT MVP | External icon licensing/provenance unresolved; original primitives instead |
| IM-07 | CB `pipeline/graph.py` `build_graph` | ADAPT | Persist workflow; mandatory research; no interactive escalation; strict transitions |
| IM-08 | CB `pipeline/graph.py` `_after_fact_validator`, `_after_code_validator`, `_after_layout_checker` L17–52 | REIMPLEMENT | Missing or invalid verdict = UNKNOWN; failures never become release PASS |
| IM-09 | CB `pipeline/ast_guards.py` `run_guards` | ADAPT | Layout/design lint, never a security sandbox |
| IM-10 | CB `pipeline/visual_qa.py` `visual_qa` L182+ | ADAPT | Scene-boundary frame coverage, extra samples, evidence and artifact hash binding |
| IM-11 | CB `pipeline/render.py` `local_env`, `render_cmd`, `check_cmd` L69–127 | REJECT runtime | Local env copies secrets; dry-run executes generated Python; isolate every execution |
| IM-12 | CB `pipeline/tts/kokoro_tts.py` `generate_audio` | ADAPT | Segment TTS adapter; voice/model licensing, pronunciation and timestamps |
| IM-13 | CB `pipeline/agents/fact_validator.py` `fact_validator` | ADAPT | Evidence-linked claims; independent verification; no empty-feedback approval |
| IM-14 | CB `pipeline/llm.py` `get_client`, `call_json_budgeted` | REJECT provider binding | Claude-specific; route through budget-enforced gateway |
| IM-15 | CB `Dockerfile`, `compose.yaml` | REFERENCE | Separate control plane and render sandbox; ARM64 build; no secrets to workers |
| IM-16 | M2M `src/astra/film/scene_checks.py` `validate_manim_code_report`, `validate_latex_report` | ADAPT | Static math typography and scene QA |
| IM-17 | M2M `src/fable/tools/mathcheck.py` `screen_numbers_source`, `run_numbers`, `check_dossier` | ADAPT | Mathematical dossier, restricted input; sandbox numeric/LaTeX subprocesses |
| IM-18 | M2M `src/argon/offline.py` `offline_payloads` | REFERENCE | Deterministic fixtures; not proof of general offline generation |
| IM-19 | M2M `pyproject.toml`, current Codex/Astra/SDK runtime | REJECT MVP | Provider-specific complexity and access; no guaranteed free unattended service |
| IM-20 | EM `src/video_agent/audio_aligner.py` `align_audio_to_timeline`, `assemble_timeline_audio` | ADAPT | Bounded timing changes, intelligibility checks and per-segment artifacts |
| IM-21 | EM `src/video_agent/qa_validator.py` `validate_complete_pipeline`, `validate_timeline_file`, `validate_narration_file` | ADAPT | Technical media QA; explicit hard stop and per-run output namespace |
| IM-22 | EM `src/video_agent/graph.py` `qa_node`, `build_graph` L317–397 | REJECT orchestration | Critical failure logs but returns state; graph terminates normally; rewrite release gate |
| IM-23 | EM `src/video_agent/tools.py` `_model_chain`, `_active_model` | REFERENCE | Free-model routing; price verification before calls; shared quota ledger |
| IM-24 | EM `src/video_agent/manim_validator.py` `validate_manim_code` | ADAPT | Supplement scene lint; not an isolation boundary |
| IM-25 | TV `src/series_manager.py` `plan_new_series`, `get_or_create_active_series_task` | REIMPLEMENT | Physics curriculum and topic identity; no code copy |
| IM-26 | TV `src/db.py` `create_video`, `record_stage` | REIMPLEMENT | Durable stage identity, leases, checkpoints, recovery |
| IM-27 | TV `src/manim_runner.py` `execute_manim_script` L42–94 | REIMPLEMENT | No network, read-only root, non-root, limits, isolated input/output; no local fallback |
| IM-28 | TV `src/video_quality.py` `audit_render`, `require_quality_pass` | REIMPLEMENT | Deterministic media audit and strict missing-evidence block |
| IM-29 | TV `src/publish_policy.py` `evaluate_publish_policy` | REIMPLEMENT | Strict typed evidence; verify media and policy hashes; no truthiness-only checks |
| IM-30 | TV `src/youtube_uploader.py` `auto_publish_if_ready` L269–314 | REIMPLEMENT | Private staging, processing verification, durable upload reconciliation, release readback |
| IM-31 | TV `.github/workflows/create-video.yml` | REJECT production | Independent always-on server; GitHub for version control only |
| IM-32 | TV `src/llm.py` `generate` | REFERENCE | Provider fallback under an independently enforced $0 policy |

## 3. Proposed production contracts

TopicSpec -> EvidenceBundle -> ReviewedLesson -> SceneSpec -> RenderedScene -> NarrationTrack -> FinalMedia -> QAReport -> ReleaseDecision -> PublicationReceipt.

- A report identifies input and output SHA-256, policy/checker versions, check status, evidence, and timestamps. Missing, stale, malformed or conflicting evidence blocks release. Only an independent policy service can authorize public visibility.
- Scientific assertions: explicit assumptions, units, references, applicable formulas and independent numerical checks; structured scene data validated against approved physics. Narration amendments re-enter scientific verification.
- Renderer accepts allowlisted declarative SceneSpec first. Arbitrary Python, if later necessary, executes only in a dedicated non-root, network-disabled, resource-limited worker without secrets, Docker socket or shared writable job directories. Local fallback forbidden.
- Durable PostgreSQL job queue with bounded attempts, leases/fencing tokens, immutable stage outputs, crash recovery and unique release identities. A provider quota failure waits or switches only to verified free eligible models. No unapproved billing.
- Upload privately, persist resumable session and remote video ID, verify processing/metadata, change visibility only after bound gate pass. Unknown upload outcome requires reconciliation, not blind duplicate upload. Owner authorization and applicable YouTube API requirements are prerequisites.
- Mobile dashboard/Telegram for status, pause and alerts. No routine human review after qualification; initial setup, account recovery and material budget/policy changes remain owner responsibilities.

## 4. Qualification and acceptance backlog (all NOT RUN)

| Test | Required outcome |
|---|---|
| T01 | Wrong sign, unit, physical assumption, equation and trajectory injected separately: all block release |
| T02 | Wrong formula on rendered frame, clipped labels, overlapping objects, blank frames, invalid scene timing: detected or quarantined |
| T03 | Wrong spoken unit/number, missing narration, drift and silent audio: blocked |
| T04 | Failed/missing/malformed QA, stale hash, replaced MP4, wrong job identity: blocked |
| T05 | Render sandbox rejects secret access, network, cross-job paths and resource exhaustion; no host fallback |
| T06 | Free model exhaustion, unknown price, paid fallback and concurrency race: zero-cost policy holds |
| T07 | ARM64 native dependencies, container build, actual 2D Manim/FFmpeg/TTS/ASR run; benchmark wall time, CPU, peak RSS, disk and calls |
| T08 | Worker crash, retry limit, disk full, lease expiry and duplicate delivery: resume safely or quarantine |
| T09 | Upload timeout after remote success, token revocation, processing failure and visibility update failure: no duplicate or premature public release |
| T10 | Distinct lessons with repeated superficial variants, uncertain asset license, synthetic-content disclosure decisions: appropriate policy outcomes |
| T11 | Benchmark at least 30 distinct trial lessons across initial topic types; independently label seeded defects, report detection and false-rejection rates; no automatic public release before acceptance |
| T12 | Deploy and operate from mobile only; simulate server loss, restore backup, owner stop and recovery |

## 5. Primary external constraints

- Oracle Always Free ARM A1: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm — 2 OCPU / 12 GB equivalent; capacity and idle reclamation risk.
- OpenRouter: https://openrouter.ai/collections/free-models — 50 free requests/day without qualifying purchased credits; rate limits and model availability vary. At 10 requests/lesson the nominal upper bound is 5/day before retries or other requests.
- YouTube API: https://developers.google.com/youtube/data/guides/quota_and_compliance_audits — public/unlisted uploads from unverified projects within default quota no longer categorically restricted; user authorization and applicable rules still required.
- YouTube developer policies: https://developers.google.com/youtube/terms/developer-policies ; minimum functionality: https://developers.google.com/youtube/terms/required-minimum-functionality
- YouTube monetization: https://support.google.com/youtube/answer/1311392 — mass-produced, repetitive/inauthentic content can be ineligible; automation is not evidence of original value.

## 6. Next implementation package

PA-CS-001: typed contracts, deterministic state machine, isolated renderer interface, fail-closed release gate, zero-cost policy and offline tests. PA-CS-002: one real end-to-end non-public lesson on a provisioned cloud server. PA-CS-003: provider and ARM64 qualification, then private upload reconciliation. No public release or paid service authorized by this manifest.
