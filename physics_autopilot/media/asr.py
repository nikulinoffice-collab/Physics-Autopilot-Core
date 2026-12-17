"""Conservative transcript comparison, not a release gate or science verdict."""
import re
from physics_autopilot.core.contracts import sha256
NUMBERS=dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(),map(str,range(21))))
def tokens(value):
    if type(value) is not str or not 0<len(value)<=4096 or not value.isascii():
        raise ValueError("unsupported transcript")
    # Preserve signs, decimals, operators and unknown punctuation. Never
    # discard negation, units, or extra words to improve a match.
    parts=re.findall(r"\d+(?:\.\d+)?|[a-z]+|[^\s]",value.lower())
    return [NUMBERS.get(x,x) for x in parts if x not in (",",".","!","?")]
def compare(expected,observed):
    try:
        a,b=tokens(expected),tokens(observed)
        status="MATCH" if a and a==b else "MISMATCH"
    except ValueError:
        status="UNKNOWN"
    return {"comparison":status,"release_verdict":"UNKNOWN",
            "expected_sha256":sha256(expected.encode()) if isinstance(expected,str) else None,
            "observed_sha256":sha256(observed.encode()) if isinstance(observed,str) else None}
