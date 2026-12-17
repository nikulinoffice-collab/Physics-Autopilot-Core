# PA-CS-002 — verified CI evidence and remaining target holds

Date 2026-12-17. Architecture V3.0 unchanged. Main at start:
4ce8474bbcb6a988f01c917dff8eeb395afab9af.

## Prior STEP04 native reconciliation

Run 50041225274 completed SUCCESS on AMD64 and ARM64, jobs
154263607475 and 154263607936. Manim 0.19.0, NumPy 2.2.6, SciPy 1.15.3,
SymPy 1.13.3, Pint 0.24.4. H264/AAC synthetic tone, 854x480, 1 second.
AMD64 0.96 s / 179264 KiB; ARM64 1.27 s / 173436 KiB. No native TTS or
ASR in that probe. Pyglet license metadata unresolved.

## R1 real qualification, source 9559f048f57f5fb72a9ae0a757b5fb6413ea87a1

Run 50043461108, database job 154271311937: 39/39 offline tests and
3/3 real PostgreSQL tests PASS. Atomic outbox failure intentionally injected
with a temporary SQL check constraint: state remained LEASED and no outbox
row committed; subsequent valid completion succeeded. Real concurrent
claims, lease expiry, fencing, durable completion replay and cancellation
passed. This is a per-job stage queue, not yet a multi-stage unattended
worker/outbox delivery service.

Reference job 154271312348: SUCCESS. Ubuntu base digest
sha256:b70dd3c4c01054b2d52f59986b17a9b070612a0a8eee1bc8a8dde885bd120e18;
local image ID sha256:108e54877c30d31e05cfb1d55e54c374d4762e2da71cb2bf864b99423e2850d7.
Real Docker isolation probe PASS: UID 10001, loopback only, read-only root,
zero effective capabilities, no expected secrets/socket, no-new-privileges.
Trusted six-scene Manim fixture with actual offline eSpeak NG narration,
SRT and embedded subtitles, FFmpeg H264/AAC, full stream decode.
Duration 37.088 s; 1920x1080, 30 fps; wall 22.85 s and peak RSS 665224 KiB
(worker process metric, not entire cloud VM); 682966-byte MP4 SHA256
d85d8dc06c9f7e0bfd472368f3c03e8dd0b1410cb85ab336f9c21e159529e56e.
SRT 631 bytes SHA256
d264632ffa180093b1c8923404c2133cfe1e3d54ff56f87b4b0d4937f3cf0811.
Artifact hash verification and job artifact import with actual PostgreSQL
completion/outbox succeeded. Manifest SHA256
08f36773ee385f2b2b78698f53ca05b63294cac2105cf0fc044e1773a2d976f5.
Artifact ID 17110271850, expires 2026-12-24T11:38:45Z:
https://github.com/nikulinoffice-collab/Physics-Autopilot-Core/actions/runs/50043461108/artifacts/17110271850

This is temporary public-repository CI qualification evidence, not a YouTube
publication or production media. English short fixture is a development
default, not an approved channel format. The fixed script is not AI-generated;
eSpeak is an offline reference voice, not selected production Kokoro/Piper.
No ASR, independent science/visual QA or production rights clearance. No
throughput prediction from this single smoke fixture.

## R2 source ddcb64723f617707c9363980974b6031181e7055

Run 50044059496 database job 154273375245 completed SUCCESS: 42/42 offline
tests including free-tier attestation, and 3/3 PostgreSQL tests. R2 adds
owner-only local SSH activation and explicit, expiring zero-cost attestation;
no automatic provider verification. R2 native job outcome is not claimed
in this checkpoint. R3 hardens local evidence hash and candidate health
checks; new results must be read back from exact source CI.

## Disposition

R13/R14/R20/R21 remain target holds: no OCI account/VM/SSH session has been
provided, no actual billing or owner identity/revocation tested. R15 partial:
native package/container smoke evidence, no reproducible full lock/CVE/rights
clearance or actual target deployment. R16/R17 demonstrated on disposable
CI PostgreSQL and Linux filesystem; production durability/backup and
multi-stage delivery not established. R18/R19 demonstrated bounded trusted
qualification render on AMD64, not full adversarial sandbox/ARM64 speech or
actual OCI reference. All native and offline checks apply only to tested scope.
P1 remains PARTIAL. No paid resources, API calls or publication authorized.
No architecture deviations; use existing roadmap and no production Actions.
