# PA-CS-002 R1 — Cloud and reference lesson candidate

Architecture V3.0 unchanged. Starting main 4ce8474bbcb6a988f01c917dff8eeb395afab9af.
P0 tests previously passed on AMD64 and ARM64. Native STEP04 run 50041225274
now confirmed success on both (jobs 154263607475, 154263607936): Manim 0.19,
NumPy 2.2.6, SciPy 1.15.3, SymPy 1.13.3, Pint 0.24.4; 854x480 1-second
H264/AAC synthetic-tone test, 0.96s/179264 KiB AMD64 and 1.27s/173436 KiB ARM64.
Pyglet license metadata unresolved; transitive license/CVE clearance held.

| Requirement | Implementation / remaining acceptance |
|---|---|
| R13 | Phone SSH bootstrap runbook; actual VM and phone session held |
| R14 | Free-only OCI plan; actual billing and quota evidence held |
| R15 | Container candidate based on recorded Ubuntu digest, top-level dependencies; full reproducible lock, native target build and vulnerability/rights clearance held |
| R16 | PostgreSQL durable per-job stage queue, DB clock, row lock, lease fencing, completion/outbox same transaction; real service tests scheduled by CI |
| R17 | Private Linux dirfd content-addressed artifact store, atomic no-clobber publication, hash readback and cross-job scope tests |
| R18 | Fixed trusted renderer, no network/host mounts/secrets, non-root, readonly root, caps dropped, no-new-privileges, bounded tmpfs, CPU/RAM/PID/time; probes in CI, target escape/timeout drills held |
| R19 | Original fixed reference lesson: six Manim segments with eSpeak NG narration, measured timing, SRT and MP4, decode check and persistence; qualification only, pending actual CI result and target VM |
| R20 | Explicit source/image candidate checkout and rollback runbook; deployment/restore drills held |
| R21 | SSH/SFTP owner control plan, no exposed database or app; real account authentication and revocation tests held |

Reuse IM-02/12/20: existing Manim, audio duration and sample planner; fixed
trusted template rather than AI generated code. IM-26/27: canonical PostgreSQL
and isolation implementation, no unlicensed TV code. T04/T05/T07/T08/T12
are only accepted within actual evidence boundaries. No new architecture
or roadmap. P1 remains partial until R13–R21 accepted on real target.

eSpeak NG (GPL-3.0-or-later software, https://github.com/espeak-ng/espeak-ng)
is a temporary local qualification voice, not replacement of Kokoro/Piper
candidate stack. No voice model download or external paid API. Exact software,
font, model/output licensing and commercial suitability remain held. Do not
distribute the container as a production release. The fixture script is
original, not autonomous research or independent scientific QA. Public
publication remains NO-GO. CI is bounded software testing, never production.

Source-only package; verify real CI outcomes separately. No secrets, channel,
external publishing or account actions. No real cloud billing verified.

Verified run evidence and remaining holds: [PA-CS-002 checkpoint](checkpoints/PA_CS_002_R1_R2.md). R2/R3 extend the owner CLI without claiming real target acceptance.
