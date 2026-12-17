"""Bounded deterministic mechanics evaluation of the existing SceneSpec families.
No generated code or expressions are executed. This is a candidate numerical
oracle, not independent review of an arbitrary narration or animation.
"""
import math
from physics_autopilot.core.contracts import expect, require, obj, number, enum, array

def samples(scene):
    p=expect(scene,"SceneSpec")
    a={k:v["value"] for k,v in p["parameters"].items()}
    family=p["family"]
    result=[]
    for t in p["checkpoints_s"]:
        if family=="uniform_motion":
            values={"position_m":a["x0"]+a["velocity"]*t,
                    "velocity_m_s":a["velocity"]}
        elif family=="constant_acceleration":
            values={"position_m":a["x0"]+a["velocity"]*t+0.5*a["acceleration"]*t*t,
                    "velocity_m_s":a["velocity"]+a["acceleration"]*t}
        elif family=="free_fall":
            y=a["height"]-0.5*a["gravity"]*t*t
            require(y>=-1e-6,"checkpoint past ground impact")
            values={"height_m":max(0.0,y),"velocity_m_s":-a["gravity"]*t}
        elif family=="newton2":
            # Net force is one-dimensional and constant; no inferred initial conditions.
            values={"acceleration_m_s2":a["net_force"]/a["mass"]}
        elif family=="work_energy":
            # Signed collinear force/displacement. Work, not final kinetic energy.
            values={"work_j":a["force"]*a["displacement"]}
        else:
            raise ValueError("unsupported family")
        require(all(math.isfinite(v) for v in values.values()),"nonfinite prediction")
        result.append({"time_s":t,"values":values})
    return result

def verify_samples(scene,observed):
    """Compare exact checkpoint coverage and named quantities; no partial PASS."""
    expected=samples(scene)
    require(type(observed) is list and len(observed)==len(expected),"checkpoint coverage")
    for e,o in zip(expected,observed):
        require(type(o) is dict and set(o)=={"time_s","values"},"invalid sample")
        number(0,600)(o["time_s"])
        require(o["time_s"]==e["time_s"],"checkpoint mismatch")
        require(type(o["values"]) is dict and set(o["values"])==set(e["values"]),
                "quantity coverage mismatch")
        for key,v in e["values"].items():
            actual=o["values"][key]
            number(-1e12,1e12)(actual)
            require(math.isclose(actual,v,rel_tol=1e-9,abs_tol=1e-8),"prediction mismatch")
    return True
