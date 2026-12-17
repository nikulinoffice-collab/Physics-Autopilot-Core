"""Fixed original P1 lesson data; not LLM output or independent QA."""
from physics_autopilot.core.contracts import Record

SCENE = Record.make("SceneSpec", {
    "job_id":"reference-free-fall","revision":1,"scene_id":"fall",
    "family":"free_fall","parameters":{
        "height":{"value":20,"unit":"m"},"gravity":{"value":10,"unit":"m/s^2"}},
    "claim_ids":["height","velocity","impact"],"camera":"fixed_2d",
    "layout":"diagram_graph","duration_s":2,"checkpoints_s":[0,1,2]})

SEGMENTS = (
    "How far does a dropped ball fall in two seconds? Let us calculate its motion.",
    "Start twenty meters above the ground, at rest. Ignore air resistance.",
    "Use ten meters per second squared for gravity. Upward is positive.",
    "Watch the ball fall. After one second, it has fallen five meters.",
    "After two seconds, it reaches the ground at twenty meters per second downward.",
    "Distance grows with time squared. Velocity changes linearly until impact.",
)
