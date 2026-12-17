"""Pure request/response adapters for explicit text routes, NO HTTP client.
Qualification only. Trusted account evidence must be verified before enabling
a future live transport. A free suffix alone is not adequate authorization.
"""
from dataclasses import dataclass
import re
from physics_autopilot.core.contracts import require, text, integer, obj, decode, canonical
from .gateway import Route

ENDPOINTS={"openrouter":"https://openrouter.ai/api/v1/chat/completions",
           "groq":"https://api.groq.com/openai/v1/chat/completions"}

@dataclass(frozen=True,slots=True)
class TextRequest:
    endpoint:str
    body:bytes

def prepare(route,system,prompt,max_tokens,*,upstream=None):
    require(type(route) is Route and route.provider in ENDPOINTS and
            route.capability=="text","unsupported route")
    require(route.price_microdollars==0 and route.free_verified and
            route.billing_verified and route.commercial_use,"unverified route")
    text(8192)(system); text(65536)(prompt); integer(1,2048)(max_tokens)
    # Reject unpaired Unicode surrogates, which JSON escapes can otherwise hide.
    system.encode("utf-8",errors="strict")
    prompt.encode("utf-8",errors="strict")
    body={"model":route.model,"messages":[{"role":"system","content":system},
            {"role":"user","content":prompt}],"max_tokens":max_tokens,"stream":False,
            "temperature":0.2}
    if route.provider=="openrouter":
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*:free",
                             route.model) is not None,"exact named free variant required")
        require(type(upstream) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",upstream),
                "exact upstream provider required")
        body["provider"]={"only":[upstream],"order":[upstream],"allow_fallbacks":False,
                          "require_parameters":True,"max_price":{"prompt":0,"completion":0}}
    else:
        require(upstream is None and ":" not in route.model,"unsupported Groq model selector")
        # No automatic provider/model routing. Groq free account evidence is
        # required externally; a model ID does not imply free billing.
    return TextRequest(ENDPOINTS[route.provider],canonical(body))

def interpret(route,http_status,body,*,expected_upstream=None):
    """Reject ambiguous response, wrong model, tool calls or incomplete output.
    Status strings are classification only; this module never trusts HTTP
    supplied by an untrusted caller as production evidence.
    """
    integer(100,599)(http_status)
    if http_status==429:
        return ("RATE_LIMIT",None)
    if http_status!=200:
        return ("UNKNOWN",None)
    try:
        p=decode(body)
        require(type(p) is dict and "error" not in p,"provider error")
        require(p.get("model")==route.model,"unverified returned model identity")
        if route.provider=="openrouter":
            require(expected_upstream is not None and p.get("provider")==expected_upstream,
                    "unverified returned provider identity")
        choices=p["choices"]
        require(type(choices) is list and len(choices)==1,"one completion required")
        c=choices[0]; m=c["message"]
        require(c["finish_reason"]=="stop" and m["role"]=="assistant" and
                not m.get("tool_calls") and not m.get("function_call") and not m.get("refusal"),
                "incomplete or non-text completion")
        text(65536)(m["content"])
        m["content"].encode("utf-8",errors="strict")
        usage=p["usage"]
        for k in ("prompt_tokens","completion_tokens","total_tokens"):
            integer(0,1_000_000)(usage[k])
        require(usage["total_tokens"]==usage["prompt_tokens"]+usage["completion_tokens"],
                "inconsistent token usage")
        if route.provider=="openrouter":
            require(type(usage.get("cost")) in (int,float) and usage["cost"]==0,
                    "missing or nonzero reported cost")
        return ("SUCCESS",m["content"])
    except (ValueError,TypeError,KeyError,AttributeError):
        return ("UNKNOWN",None)
