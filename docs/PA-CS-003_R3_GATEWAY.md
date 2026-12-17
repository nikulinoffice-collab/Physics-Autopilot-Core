# PA-CS-003 R3 — durable zero-cost routing candidate

Frozen architecture V3.0; source base 60f7e96b561a91713f87953a8a4f9e57dff0da79.
R06/R07/R22–R24, IM-05/23/32, T06. P1 target HOLD remains.
Reuse the existing Route policy; no alternate provider orchestrator. Real
PostgreSQL candidate ledger reserves before any injected transport call, binds
operation payload, exact route and immutable budget; locks global/account
capacity and conservatively counts every attempt. Rate limit can select a
different verified account/provider group within 3 attempts; unknown response
or crash with RESERVED state never retries. No automatic quota reset, no
credit purchasing or paid fallback. The policy cannot be replaced by simply
restarting with a larger allowance.

Pure request/response codecs for OpenRouter/Groq explicit text model routes.
No HTTP implementation or credentials, no live inference. OpenRouter exact
named free variants only, single allowlisted upstream, no fallback, zero
prompt/completion price cap. Response identity, usage and reported cost
checked conservatively. Groq account eligibility must be verified externally.
Unknown/mismatched model names or cost cause hold (possibly conservative
false rejection until actual API validation). Provider response evidence
must come from authenticated transport in later qualification, not user data.
No transport or route-policy changes from model output.

Reference docs checked 2026-12-17:
- https://openrouter.ai/collections/free-models
- https://openrouter.ai/docs/guides/routing/provider-selection
- https://console.groq.com/docs/openai
- https://console.groq.com/docs/rate-limits
These describe free variants/quotas and request shapes, not account-specific
eligibility, exact pricing or commercial rights proof. No provider use charged
or authorized by this package. Remaining: authenticated account evidence,
expiry/revocation at use time, token/rate windows and rolling policy renewal,
verified live transport, provider/model rights, durable usage receipts and
independent model review. No P2 acceptance.

R2 evidence: run 50047501768 success, 49/49 offline and 4/4 SymPy/Pint tests
on both AMD64 and ARM64 (106 executions). Guard 50047513056 success.
R3 adds wire tests and real disposable PostgreSQL candidate tests; CI outcome
must be read from exact commit before claiming success.
