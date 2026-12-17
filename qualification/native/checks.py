"""Native package and codec smoke probes, not scientific or production acceptance."""
import json
from pathlib import Path
import sys
import platform
import importlib.metadata as md

def numeric_probe():
    import manim
    import numpy as np
    from scipy.integrate import solve_ivp
    import sympy as sp
    import pint
    g, h, t = sp.symbols("g h t", positive=True)
    y = h-g*t**2/2
    assert sp.diff(y,t).subs({g:10,t:2}) == -20
    assert y.subs({h:20,g:10,t:2}) == 0
    sol = solve_ivp(lambda _, state: (state[1],-10.0), (0.0,2.0),
                    (20.0,0.0), t_eval=[0.0,1.0,2.0], rtol=1e-10, atol=1e-12)
    assert sol.success
    assert np.allclose(sol.y[0],[20,15,0],atol=1e-8,rtol=0)
    assert np.allclose(sol.y[1],[0,-10,-20],atol=1e-8,rtol=0)
    u=pint.UnitRegistry()
    assert ((10*u.meter/u.second**2)*(2*u.second)**2/2).to("meter").magnitude == 20
    print("NATIVE_NUMERIC_SMOKE PASS",platform.machine(),json.dumps({
        n:md.version(n) for n in ("manim","numpy","scipy","sympy","pint")},sort_keys=True))
    for dist in sorted(md.distributions(),key=lambda d:(d.metadata.get("Name") or "").lower()):
        m=dist.metadata
        licenses=m.get_all("License-Expression") or []
        if not licenses:
            licenses=[x for x in m.get_all("Classifier",[]) if x.startswith("License ::")]
        if not licenses:
            licenses=[(m.get("License") or "UNRESOLVED").replace("\n"," ")[:160]]
        print("DEPENDENCY",m.get("Name"),dist.version,json.dumps(licenses,ensure_ascii=True))

def media_probe(path):
    data=json.loads(Path(path).read_text())
    video=[s for s in data["streams"] if s["codec_type"]=="video"]
    audio=[s for s in data["streams"] if s["codec_type"]=="audio"]
    assert len(video)==len(audio)==1
    assert video[0]["codec_name"]=="h264" and audio[0]["codec_name"]=="aac"
    duration=float(data["format"]["duration"])
    assert 0.5<=duration<=2.0
    print("NATIVE_MEDIA_SMOKE PASS",json.dumps({
        "width":video[0]["width"],"height":video[0]["height"],"duration_s":duration,
        "video_codec":"h264","audio_codec":"aac","audio_kind":"synthetic tone NOT speech",
        "release":"NO-GO"},sort_keys=True))

if __name__=="__main__":
    if len(sys.argv)==1: numeric_probe()
    elif len(sys.argv)==2: media_probe(sys.argv[1])
    else: raise SystemExit("usage: checks.py [ffprobe.json]")
