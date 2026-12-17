# STEP04 / PA-CS-001 — R2 evidence checkpoint

Date 2026-12-17. Architecture V3.0 unchanged; P0 offline source only.
Base main: 1963c0cf534656dcee342a6c547bec2b6f499c01.
Tested R2 source: 2ce69e237f6b9ac4eaf4b51d30cf6601344cda43.
Tree: fcb94b8ba4942f916644f36c6da627c4412a1fba.

## Actual CI evidence

- STEP04 source 376f5ceb168e25a85abbada0af53274233ce52cb: run 50038129428,
  8/8 tests on AMD64 and ARM64, Python 3.12.3.
- PA-CS-001 R1 source 5f749b6fce4c11c11b52526ec4e4cf585bbc0e87:
  run 50039790533, 31/31 each architecture.
- R2: run 50040333662, jobs 154260547368 (AMD64) and 154260547083 (ARM64),
  Python 3.12.3, both completed/success, 35/35 tests each. Logs confirm
  compilation, four baseline SHA-256 checks, provenance and source hygiene,
  strict contracts, fixture quota concurrency, queue fencing/replay and
  cancellation, synthetic renderer and fail-closed synthetic release.
- PR run 50040346346 and Architecture Guard run 50040346577: completed/success.

All 11 pre-existing tracked files in main were byte-identical by Git blob
readback; no protected architecture file changed. Four root MIT license blobs
match exact upstream notice bytes. Five selected vendor source modules are
pinned by destination blob SHA and tested. No Tech Viz Bot code imported.

## Acceptance scope

R01-R12 source is implemented for the documented offline fixture scope, with
35 distinct test methods executed on both CPU architectures. This is not an
independent external audit and does not accept production PostgreSQL, native
rendering, actual free provider access, TTS, ASR, scientific review, YouTube
permissions or remote publication. The release service has no external
transport; public authorization is always false.

STEP04: selective source integration and stdlib portability qualified.
Full native dependency compatibility, license/CVE review and real cloud
deployment remain held; a separate native compatibility probe is provided
for partial T07 evidence. Do not equate public runner CI with production
cloud operation. No infrastructure or AI charges initiated.

Next: reconcile native probe outcome and complete P1 actual mobile-only cloud
bootstrap and single non-public reference lesson under the frozen roadmap.
P2-P7 and production remain NO-GO. No architecture deviations.
