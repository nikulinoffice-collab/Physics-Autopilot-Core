# Derived from nicglazkov/Chalkboard @ 85fd690f52a6c9f605ba8e55087813864cb29cfc, pipeline/visual_qa.py, lines 96-145.
# MIT license: third_party/licenses/CB.txt. Selected functions only; not an upstream runtime.
def _segment_boundary_timestamps(
    segments: list[dict],
    max_frames: int = 10,
) -> list[tuple[float, int, str]]:
    """
    Compute frame timestamps at segment boundaries.

    Returns list of (timestamp_sec, segment_index, script_text) tuples, capped
    at max_frames. Samples:
      - t=0.5  (intro, before first content)
      - end of each segment (cumulative sum of actual_duration_sec)
      - midpoint of any segment longer than 4s
    """
    timestamps: list[tuple[float, int, str]] = []
    cumulative = 0.0

    # Intro sample
    timestamps.append((0.5, 0, segments[0].get("text", "") if segments else ""))

    for i, seg in enumerate(segments):
        dur = seg.get("actual_duration_sec", seg.get("estimated_duration_sec", 2.0))
        text = seg.get("text", "")

        # Midpoint for long segments
        if dur > 4.0:
            mid_t = cumulative + dur / 2.0
            timestamps.append((round(mid_t, 2), i, text))

        # "End of segment" = the settled frame just before the 0.5s hand-off
        # fade; sampling the boundary itself catches content mid-fade.
        end_t = cumulative + max(dur * 0.5, dur - 0.8)
        cumulative += dur
        timestamps.append((round(end_t, 2), i, text))

    # Deduplicate and sort. Float equality is safe here: all timestamps are
    # either the literal 0.5 or cumulative sums rounded to 2 decimal places.
    seen: set[float] = set()
    unique: list[tuple[float, int, str]] = []
    for t, idx, txt in sorted(timestamps, key=lambda x: x[0]):
        if t not in seen:
            seen.add(t)
            unique.append((t, idx, txt))

    # Cap to max_frames, keeping even distribution
    if len(unique) <= max_frames:
        return unique

    step = len(unique) / max_frames
    return [unique[round(i * step)] for i in range(max_frames)]
