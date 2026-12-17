# STEP04 — selective upstream integration, R1

Source main: 1963c0cf534656dcee342a6c547bec2b6f499c01; architecture V3.0 unchanged. This branch is a candidate, not an accepted production core. Scope R12 and preparatory evidence for R08/R10/R11/R19/R34/R36/R38/R40/R42 (see actual roadmap); no requirement acceptance solely from these helpers. T02/T03/T05/T07/T10 remain native/qualification holds. No paid operation or YouTube authorization.

## Decision: no whole-repository fork

Chalkboard remains primary media design reference and supplies the first executable source. Its graph can escalate to a user and continue rendering with layout warnings; its default local renderer copies process environment, and its application image combines control and rendering. Its Anthropic client and SQLite checkpointer conflict with the mandatory zero-cost gateway and PostgreSQL state boundary. Keep useful media functions, not a second orchestration stack. C2V renders generated Python via host subprocess and assumes Manim 0.19. M2M current runtime is SDK/provider-specific and its Manim candidate is <0.20. EM uses external MCP and its qa_node logs critical failure then returns state. No whole-stack compatibility or license conclusion is warranted. Tech Viz Bot is reference-only, no copied code.

## R1 integration decisions (all 32 IM IDs retained)

| IM IDs | Disposition | Result |
|---|---|---|
| 01,02 | Candidate design only | Scene compiler and verified section worker not implemented |
| 03 | Partial candidate source | Pure C2V error classifier, no repair execution |
| 04,05,06 | Excluded | Host code execution, direct provider calls, external assets |
| 07,08 | Hold / custom canonical workflow | No alternate graph; PA-CS-001 pending |
| 09 | Hold | Design/layout lint must work with trusted compiler |
| 10 | Partial candidate source | CB per-scene sample planner, no visual LLM or final video evidence |
| 11 | Excluded | Host execution and environment propagation |
| 12 | Partial candidate source | CB cue parser, actual Kokoro runtime held |
| 13 | Hold | Independent evidence-linked scientific review |
| 14 | Excluded | Direct Claude binding |
| 15 | Reference only | Split worker images and native proof pending |
| 16 | Partial candidate source | M2M AST template observations; LaTeX/native validation held |
| 17,18 | Hold / reference | Math dossier and independent numeric fixtures |
| 19 | Excluded | Provider-specific runtime |
| 20 | Partial candidate source | EM PCM duration probe; alignment held |
| 21,22 | Hold / reject upstream graph | Upstream validators not sufficient for fail-closed QA |
| 23,24 | Reference / hold | Free-provider chain and lint not qualified |
| 25,26,27,28,29,30 | Hold / clean-room only | TV unlicensed; no imported code |
| 31 | Excluded | No production on Actions |
| 32 | Reference | Budget gateway remains canonical |

## Provenance and dependency boundary

Five extracted modules, four MIT projects. Exact upstream revisions, file blob IDs, selected line ranges and notices are recorded in third_party/provenance.json and third_party/licenses/. Only standard library modules required by this candidate. No dependency installation, model download, arbitrary generated code, external network call, or publishing path. Candidate APIs in media/reuse.py enforce bounded inputs and return observations, not gate PASS. AST inspection is never a sandbox. WAV validation assumes a trusted per-job file, not yet native artifact isolation. Frame sampling omits full-decode/event coverage and does not establish accuracy. The vendor modules are internal; do not call them directly from production.

Native dependency conflicts: CB requirements-render pins Manim 0.21.0, C2V requirements pins 0.19.0, M2M optional Astra specifies >=0.19,<0.20. CB additionally uses separate Python 3.12 environment for Kokoro, system Cairo/Pango, TeX, FFmpeg, espeak and fonts. EM main requires Python >=3.12 with LangGraph/LangChain/FastMCP and separate audio/MCP servers. Do not merge these dependency lists. A single compatible native build must be selected through a real install and measured ARM64/x86_64 tests. Voice weights, fonts, model outputs and transitive licenses/CVEs remain unqualified. No paid or unknown-cost route is authorized.

## Acceptance and next steps

CI is configured for stdlib tests on AMD64 and ARM64, architecture checksum check and compilation. CI alone is not target VM qualification. A real cloud instance has not been provided; native Docker/Manim/Kokoro/Whisper and sandbox adversarial tests cannot be claimed. Source acceptance requires readback and tests, then native qualification of components that need it. PA-CS-001 remains next after STEP04 qualification; source work may proceed only with frozen contracts. No architecture drift, no publication. Record actual CI outcome separately, not in this candidate description.
