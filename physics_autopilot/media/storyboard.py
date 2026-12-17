"""Bounded typed storyboard candidate, not render or release permission.
R33: exactly one validated SceneSpec per narration segment, fixed ordering,
job/revision and claim identity. Physical time differs from presentation time.
"""
from physics_autopilot.core.contracts import (
    Record,expect,require,canonical,digest_json,sha256,number,
)
from physics_autopilot.science.mechanics import samples

def compile_storyboard(lesson,scenes,presentation_seconds):
    p=expect(lesson,"ReviewedLesson")
    require(type(scenes) in (tuple,list) and type(presentation_seconds) in (tuple,list)
            and len(scenes)==len(presentation_seconds)==len(p["segments"]),
            "one scene per segment required")
    output=[];seen=set();elapsed=0.0
    for segment,scene,seconds in zip(p["segments"],scenes,presentation_seconds):
        s=expect(scene,"SceneSpec")
        number(1,600)(seconds)
        require(s["job_id"]==p["job_id"] and s["revision"]==p["revision"],
                "scene job/revision mismatch")
        require(s["scene_id"] not in seen,"duplicate scene identity")
        seen.add(s["scene_id"])
        require(set(s["claim_ids"])==set(segment["claim_ids"]),"segment claim coverage mismatch")
        require(seconds>=s["duration_s"],"presentation shorter than physics interval")
        start=elapsed;elapsed+=seconds
        require(elapsed<=1800,"lesson duration budget exceeded")
        output.append({"segment_id":segment["segment_id"],"scene_digest":scene.digest,
            "narration_digest":digest_json(segment),"scene":s,
            "presentation_start_s":start,"presentation_end_s":elapsed,
            "physical_samples":samples(scene)})
    return canonical({"schema":1,"qualification_only":True,"lesson_digest":lesson.digest,
        "scenes":output,"duration_s":elapsed,"native_render":False,"release":"NO-GO"})

def validate_storyboard(data,lesson,scenes,presentation_seconds):
    require(type(data) is bytes and data==compile_storyboard(lesson,scenes,presentation_seconds),
            "storyboard differs from exact inputs")
    return sha256(data)
