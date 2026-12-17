# Native compatibility probe (STEP04, partial T07)

CI-only smoke test of Manim/Cairo/Pango/LaTeX and FFmpeg with trusted synthetic
animation and tone. No AI, voice/model downloads, YouTube, production video or
secrets. Use standard public CI runners only for software qualification.

Manim 0.19.0 aligns with C2V and M2M candidate ranges; Chalkboard's 0.21.0
stack is not imported. Top-level versions are pinned for the probe, not a
production lock. Root license evidence: Manim v0.19.0 LICENSE
774f5965700a59c2c7df2d4c234209d1da333c3e (MIT); SymPy sympy-1.13.3 LICENSE
0744f229d697ca3ed1b1b257bfdb70e3eecf0b9e (BSD-style); Pint 0.24.4 LICENSE
49aec52e352cb22ac004957001830297944c6a0f (BSD-style). Dependency license
metadata in logs is inventory, not legal clearance. Full transitive licenses,
CVEs, reproducible OS and package hashes remain P1 holds. FFmpeg licensing
depends on build options; this test does not authorize distribution.

No Kokoro/Whisper weights, actual speech, native sandbox, real OCI VM, Docker
isolation or mobile deployment acceptance.
