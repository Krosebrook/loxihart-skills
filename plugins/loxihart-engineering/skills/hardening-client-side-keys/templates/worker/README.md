# lox-llm-proxy

A fail-closed Cloudflare Worker that proxies LLM calls (Anthropic, OpenAI, Google) so **browser tools never hold provider API keys**. Use it to harden any browser tool that calls provider APIs directly.

## Why this exists

Two failure modes it removes:
1. **Broken client-side calls** — a page calls `api.anthropic.com` from the browser with no key (401).
2. **Keys in the browser** — a tool holds Anthropic/OpenAI/Google keys in page memory and uses Anthropic's `dangerous-direct-browser-access` header.

The proxy holds keys as Worker secrets. The browser calls the Worker; the Worker adds auth and forwards.

## Security model (why it isn't just an open proxy)

An open proxy holding your keys is *worse* than BYOK — it's an uncapped wallet. This Worker is **fail-closed** and layered:

| Control | Behavior |
|---|---|
| **Auth (required)** | Configure **exactly one**: Turnstile (browser) or a bearer token (server-to-server). Configure neither → every request 503s. |
| **Origin lock** | POSTs must come from an `ALLOWED_ORIGINS` host, else 403. |
| **Model allowlist** | Only known model IDs forward (`src/lib.ts` → `ALLOWED_MODELS`), else 400. The retired `claude-sonnet-4-20250514` is intentionally absent. |
| **Output token cap** | Every request must send `max_tokens`, `max_completion_tokens` or `maxOutputTokens`. Missing, or over `MAX_TOKENS_CAP` → 400. So is asking for more than one answer (`n`, `candidateCount`). |
| **Body size cap** | Over `MAX_BODY_BYTES` → 413. |
| **Rate limit** | Per-IP `RATE_PER_MIN` → 429. |
| **Daily spend cap** | Global `DAILY_CAP` requests/day → 429. |
| **Timeout** | Upstream calls abort at 30s → 502. |

**Do not ship `LOX_PROXY_TOKEN` in client HTML** — a static token on a public page is extractable. For public browser tools use **Turnstile** (the browser proves "a human on my origin" without a reusable secret). Use the bearer token only for server-to-server callers. For a private toolset, put Cloudflare Access in front of the Worker instead.

## Setup

```bash
npm install
cp .dev.vars.example .dev.vars   # fill in for local dev only; never commit

# Create the KV namespace for rate-limit / spend counters, paste id into wrangler.toml:
npx wrangler kv namespace create RL

# Set production secrets (never in wrangler.toml or git):
npx wrangler secret put ANTHROPIC_API_KEY
npx wrangler secret put OPENAI_API_KEY        # optional
npx wrangler secret put GOOGLE_API_KEY        # optional
npx wrangler secret put TURNSTILE_SECRET      # browser mode (recommended)
# OR, for server-to-server only:
npx wrangler secret put LOX_PROXY_TOKEN

# Edit wrangler.toml [vars]: ALLOWED_ORIGINS, caps.
npm test           # unit tests
npm run typecheck  # strict TS, includes the Worker
npm run deploy
```

**Upgrading a Worker deployed from the older template:** the bearer secret is now `LOX_PROXY_TOKEN` (it was `FF_PROXY_TOKEN`) and the Worker name is now `lox-llm-proxy` (it was `ff-llm-proxy`). Do these steps in order, before the new code takes traffic. Skip them and every bearer call fails: with no `LOX_PROXY_TOKEN` set (and no Turnstile secret) the Worker answers 503 "proxy auth not configured", and with a different value it answers 401.

1. Pick the Worker. To update the existing Worker and keep its URL, set `name` in `wrangler.toml` to that Worker's deployed name first (`ff-llm-proxy` only if that is what it is deployed as), because `wrangler secret put` writes to whichever Worker that name points at. To move to a new `lox-llm-proxy` Worker instead, leave the new name and plan to re-run every `wrangler secret put` for it.
2. Keep the existing Worker's settings. Copy its `[[kv_namespaces]]` id, `ALLOWED_ORIGINS` and cap values (`MAX_TOKENS_CAP`, `MAX_BODY_BYTES`, `RATE_PER_MIN`, `DAILY_CAP`) into `wrangler.toml`, and skip the Setup section's `wrangler kv namespace create` step. Otherwise every POST gets 403 from the origin lock and the rate and spend counters start over. The origin lock runs before auth, so bearer callers get 403 too: they must send an `Origin` header that is in `ALLOWED_ORIGINS`.
3. Run `npx wrangler secret put LOX_PROXY_TOKEN` with the same token value your server-to-server callers already send.
4. Rename `FF_PROXY_TOKEN` to `LOX_PROXY_TOKEN` in any existing local `.dev.vars` file, or `wrangler dev` fails bearer calls the same way locally.
5. Make every caller send an output limit under its provider's own name (`max_tokens` for Anthropic). Older versions let a request through without one; this version answers 400.
6. List the models your callers name today. The old and new lists differ, and a model that is not on the running Worker's list gets 400. `gpt-4o`, `gpt-4o-mini` and the Gemini 1.5 models are gone from `ALLOWED_MODELS` in `src/lib.ts`, so add back any that a caller still names, for the switch only.
7. Deploy. If you created a new Worker, repoint each caller's `PROXY_BASE` to it before retiring the old one.
8. Move each caller to a model on the new list, then take the old names off it and deploy again.

## API

`POST /v1/anthropic` · `POST /v1/openai` · `POST /v1/google`
Body = the provider-native request body, plus (browser/Turnstile mode) a `_turnstile` field with the widget token. Google's model goes in `body.model`; the Worker moves it to the URL path. `GET /health` → `{ ok: true }`.

Wire a tool by setting `PROXY_BASE` to your deployed Worker URL and calling `${PROXY_BASE}/v1/<provider>` instead of the provider host, with no provider key.

## Known limits (honest)

- **KV counters are read-then-write**, not strictly atomic — a burst can slightly overshoot a cap. It's a cost guardrail, not billing. Use a Durable Object for exact accounting.
- **No streaming** — responses are buffered then returned. Add SSE passthrough if a tool needs token streaming.
- **Hyper3D/Rodin is not proxied** — it stays BYOK in the 3D tool by design (it's the paid core; proxying would put every user's generation on the operator's bill).
- Model allowlist is a manual list — update `ALLOWED_MODELS` when a provider ships or retires models.

## Acceptance checklist

- [x] No secret in source or bundle; keys are Worker secrets
- [x] `.dev.vars.example` documents every var, placeholders only
- [x] Fail-closed auth (Turnstile or bearer); 503 if unconfigured
- [x] Origin lock + model allowlist + token/body caps + rate + daily cap
- [x] Every catch handled; upstream timeout; no key/user-content logging
- [x] ≥3 unit tests (`npm test`), strict typecheck clean
- [ ] `wrangler deploy` — operator runs with real secrets
