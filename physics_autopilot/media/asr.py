"""Conservative English scientific transcript grammar; never science acceptance."""
import re
from physics_autopilot.core.contracts import sha256
SMALL="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="twenty thirty forty fifty sixty seventy eighty ninety".split()
NUMBERS={**dict(zip(SMALL,map(str,range(20)))),**dict(zip(TENS,map(str,range(20,100,10))))}
DIGITS=set(SMALL[:10])
def tokens(value):
    if type(value) is not str or not 0<len(value)<=4096 or not value.isascii():
        raise ValueError("unsupported transcript")
    s=value.lower()
    # Admit only unambiguous bounded spoken forms; never drop signs, units,
    # operators or negation. No conversion between different physical units.
    s=re.sub(r"\b("+"|".join(TENS)+r")[- ]("+"|".join(SMALL[1:10])+r")\b",
             lambda m:str(int(NUMBERS[m[1]])+int(NUMBERS[m[2]])),s)
    s=re.sub(r"\b("+"|".join(SMALL[1:10])+r") hundred(?:(?: and)? ("+"|".join(SMALL[1:]+TENS)+r"|\d{1,2}))?\b",
             lambda m:str(100*int(NUMBERS[m[1]])+int(NUMBERS.get(m[2],m[2] or "0"))),s)
    s=re.sub(r"\b(?:"+"|".join(NUMBERS)+r")\b",lambda m:NUMBERS[m[0]],s)
    s=re.sub(r"(?<![\d.])(\d+) point ((?:[0-9](?: [0-9])*)(?![\d.]))",
             lambda m:m[1]+"."+m[2].replace(" ",""),s)
    # Strict explicit fractions and exponent language. Do not equate x squared
    # to 2*x, or half a unit to a bare numeric value.
    s=re.sub(r"\b(\d+) over (\d+)\b",r"\1/\2",s)
    s=re.sub(r"\bto the power of (\d+)\b",r"^\1",s)
    s=re.sub(r"(?<=\w) squared\b"," ^2",s)
    s=re.sub(r"(?<=\w) cubed\b"," ^3",s)
    s=re.sub(r"(?<![\w\d])minus (?=\d)","- ",s)
    s=re.sub(r"(?<![\w\d])plus (?=\d)","+ ",s)
    # Preserve interior comma/period between digits (ambiguous separators).
    s=re.sub(r"(?<!\d)[,.!?]|[,.!?](?!\d)"," ",s)
    return re.findall(r"\d+(?:\.\d+)?|[a-z]+|[^\s]",s)
def compare(expected,observed):
    try:
        a,b=tokens(expected),tokens(observed)
        status="MATCH" if a and a==b else "MISMATCH"
    except (ValueError,TypeError):
        status="UNKNOWN"
    return {"comparison":status,"release_verdict":"UNKNOWN",
            "expected_sha256":sha256(expected.encode()) if isinstance(expected,str) else None,
            "observed_sha256":sha256(observed.encode()) if isinstance(observed,str) else None}
