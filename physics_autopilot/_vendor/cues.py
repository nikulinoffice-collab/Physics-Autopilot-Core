# Derived from nicglazkov/Chalkboard @ 85fd690f52a6c9f605ba8e55087813864cb29cfc, pipeline/cues.py, lines 16-128.
# MIT license: third_party/licenses/CB.txt. Selected functions only; not an upstream runtime.
from __future__ import annotations

import re
from bisect import bisect_left

_MARKER = re.compile(r"\[\[\s*(\d+)\s*\]\]")
# Beat markers: [[beat]] / [[pause]] ask for a deliberate silent pause at that
# point (pipeline/pacing.py). Like cue markers they are never spoken or shown.
_BEAT = re.compile(r"\[\[\s*(?:beat|pause)\s*\]\]", re.IGNORECASE)
# Chapter markers: [[ch: Short title]] start a chapter at the next word
# (pipeline/chapters.py). Written right before a cue marker, the chapter starts
# when that cue's visual lands. Never spoken or shown.
_CHAPTER = re.compile(r"\[\[\s*(?:ch|chapter)\s*:\s*([^\]\n]*?)\s*\]\]", re.IGNORECASE)
_ANY = re.compile(r"\[\[\s*(?:(\d+)|beat|pause|(?:ch|chapter)\s*:\s*([^\]\n]*?))\s*\]\]",
                  re.IGNORECASE)
_CUE_AFTER = re.compile(r"\s*\[\[\s*(\d+)\s*\]\]")
_CUE_BEFORE = re.compile(r"\[\[\s*(\d+)\s*\]\]\s*$")


def strip_cues(text: str) -> str:
    """Text with every cue marker removed (whitespace kept natural)."""
    return parse_cues(text)[0]


def parse_cues(text: str) -> tuple[str, dict[int, int]]:
    """Remove the markers. Returns (clean_text, {cue_number: char_offset}).

    The offset points at the first non-space character after the marker in
    the clean text, i.e. the first letter of the cued word. A repeated number
    keeps its first position. Beat markers are removed too (see parse_markers).
    """
    clean, offsets, _ = parse_markers(text)
    return clean, offsets


def parse_markers(text: str) -> tuple[str, dict[int, int], list[int]]:
    """(clean_text, {cue_number: char_offset}, [beat_offset, ...]).

    Chapter markers are removed too (see parse_chapter_markers).

    Cue offsets are as in parse_cues. A beat offset is where the pause goes:
    the start of the next word after the marker (punctuation right after the
    marker is skipped: "here[[beat]]. Next" pauses before "Next"), or
    len(clean_text) for a beat at the very end of the text.
    """
    clean, offsets, beats, _ = _parse(text)
    return clean, offsets, beats


def parse_chapter_markers(text: str) -> list[tuple[int, str, int | None]]:
    """[(char_offset, title, cue_number | None), ...] for the [[ch: Title]]
    markers of a marked text, in reading order.

    The offset is the first letter of the next word in the clean text (like a
    cue). cue_number is the cue marker written right after (or right before)
    the chapter marker: the chapter then starts when that cue lands.
    """
    return _parse(text)[3]


def _parse(text: str):
    text = re.sub(r"[ \t]{2,}", " ", text or "")
    out: list[str] = []
    offsets: dict[int, int] = {}
    beats: list[int] = []
    chapters: list[tuple[int, str, int | None]] = []
    pos = 0
    for m in _ANY.finditer(text):
        out.append(text[pos:m.start()])
        pos = m.end()
        built = "".join(out)
        rest = text[pos:]
        lead = len(rest) - len(rest.lstrip())
        if built and built[-1].isspace() and rest[:1] in tuple(".,;:!?)"):
            # "here [[beat]]." -> "here.": no space before the punctuation.
            out[-1] = out[-1].rstrip()
            built = "".join(out)
            anchor = len(built)
        elif not built or built[-1].isspace():
            # "the [[1]] slope" -> "the slope": drop the space after the marker.
            pos += lead
            anchor = len(built)
        else:
            # "slope.[[2]] Then" -> "slope. Then": the word starts after the space.
            anchor = len(built) + lead
        if m.group(1) is not None:
            offsets.setdefault(int(m.group(1)), anchor)
        elif m.group(2) is not None:
            after = _CUE_AFTER.match(text, m.end())
            before = _CUE_BEFORE.search(text, 0, m.start())
            cue = after or before
            chapters.append((anchor, " ".join(m.group(2).split()), int(cue.group(1)) if cue else None))
        else:
            beats.append(anchor)
    out.append(text[pos:])
    clean = "".join(out)
    if _ANY.search(text) and not text[pos:].strip():
        # A trailing marker leaves the space before it behind: "end. [[beat]]".
        clean = clean.rstrip()
    n = len(clean)
    beat_offsets = []
    for b in beats:
        # Skip punctuation glued to the marker, then spaces: the pause sits
        # before the next spoken word.
        while b < n and not clean[b].isspace() and not clean[b].isalnum():
            b += 1
        while b < n and clean[b].isspace():
            b += 1
        beat_offsets.append(len(clean.rstrip()) if b >= len(clean.rstrip()) else b)
    clamp = lambda v: min(v, max(0, n - 1))  # noqa: E731
    return (clean, {k: clamp(v) for k, v in offsets.items()},
            sorted(set(beat_offsets)), [(clamp(a), t, c) for a, t, c in chapters])
