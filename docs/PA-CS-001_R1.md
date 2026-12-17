# PA-CS-001 R1 — offline core foundation candidate

Architecture V3.0 / Roadmap V1.0 / Master Plan V1.0 remain unchanged. Source checkpoint STEP04 R1 376f5ceb168e25a85abbada0af53274233ce52cb. STEP04 selected MIT modules passed 8 offline tests on each of AMD64 and ARM64, Python 3.12.3, CI run 50038129428. Only this dependency-free scope is qualified by those logs. Native stack, actual cloud deployment, legal/commercial eligibility of models/assets and untrusted execution isolation remain held. Do not copy upstream provider or render runtime. The frozen plan explicitly places native acceptance in P1 and later; this package implements P0 source in the candidate branch, without claiming native acceptance or bypassing the remaining STEP04 holds.

| R | Source scope | Acceptance probe |
|---|---|---|
| R01 | core/contracts.py: 10 lifecycle schemas + policy/consent | All required fields, unknown fields, version, nonfinite and unit checks |
| R02 | immutable Record, canonical bytes, artifact map, signed report bindings | Byte/metadata/policy/revision/evidence changes deny |
| R03 | core/workflow.py | Explicit sequential offline transitions; illegal and UNKNOWN rejected |
| R04 | release/gate.py | Exact G01-G14 coverage, authenticated reviewer binding, freshness, producer exclusion |
| R05 | fixture-only gate, no external publisher | Public/private scope denied; public flag false by default |
| R06 | ai/gateway.py | Exact eligible route required, blocked routes never dispatch test transport |
| R07 | FixtureQuotaLedger | Atomic shared-account/global mock quota, unknown not refunded or replayed |
| R08 | Job and FixtureDispatchGuard | Three attempts including initial, quota wait, pause, deadline, cancellation/quarantine, no new fixture side effect after cancellation |
| R09 | core/store.py QueuePort + SQLite fixture | Persistence/reopen, competing claims, lease fencing, completion replay, cancellation |
| R10 | media/compiler.py | Allowlisted SceneSpec; rejects raw code and unimplemented family |
| R11 | core/fixtures.py, tests | Synthetic records and fake media explicitly marked; deterministic free-fall |
| R12 | third_party/provenance.json and tests/test_provenance.py | MIT notices and source/destination identity; stdlib-only import/dynamic execution scan; no upstream unlicensed code |

IM-01/03/04/05/06/08/11/14/18/19/22/23/25/26/29/32; T01/T04/T05/T06/T08/T09/T10 scoped to offline fixtures only. T01 real scientific acceptance, T05 real isolation, T06 live eligibility, T08 production recovery, T09 remote reconciliation and T10 full rights checks remain pending. No P1-P7 gate is accepted by synthetic tests.

## Important boundaries

This package has no real AI, PostgreSQL, Manim, TTS, ASR, YouTube, Docker or server deployment. The SQLite queue is a persistent test double, not a second production datastore. The fixture ledger is thread-safe but not durable/distributed. Fixture HMAC keys are public artificial data and must never be used for production identity; a production reviewer identity, restricted evidence writes, atomic queue/ledger and publisher require separate qualification. The workflow state alone is not release permission. Scene parameters use fixed initial-family SI schemas; the renderer implements only one synthetic free-fall family, not a real video. The offline release evaluator cannot authorize public or private uploads even if its flag is changed. All acceptance outcomes are scoped to this source version; CI logs must be inspected before declaring a pass. No secrets, private strategy or paid resources.

## Dependency and source hygiene

No third-party Python packages are needed for P0. Standard library only, tested interpreter version recorded by CI. For native dependencies later: qualify one compatible Python/Manim version; lock exact transitive versions with hashes per platform, pin container image digests, record SBOM and audit vulnerabilities/licensing; include all required notices. No unreviewed dynamic imports or generated-code execution. Do not adopt unverified model or asset licenses. No blanket license is assigned to original project code by this package; MIT notices apply to identified upstream fragments. Secrets remain outside the public core; production credentials only in separately scoped secret storage, never fixtures, prompts, logs or rendering workers.

## Handover

Candidate source only, no architecture deviations; PR #1 remains subject to review and actual CI evidence. Native P1 is next once P0 offline acceptance and residual STEP04 qualification are reconciled. Production NO-GO.
