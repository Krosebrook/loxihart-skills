---
name: managing-credential-lifecycle
metadata:
  version: "2.2.0"
description: >
  Manages the lifecycle of API keys, tokens, and credentials across a multi-service production
  stack — inventory, rotation schedules, audit procedures, and emergency revocation for Vercel
  env vars, Supabase service keys, the n8n credential store, Anthropic API keys, and MCP
  server tokens. Use when the user mentions: rotate credentials, API key rotation, credential audit, service
  key expired, key compromised, secrets management, credential sprawl, or preparing a security
  review. Not for writing application auth or login flows (use kyle-vibe-coding) and not for
  storing secrets in code.
---

## Evals

**Should trigger:**
1. "The Anthropic API key got committed to a repo — rotate it"
2. "Audit what credentials we actually have live in production right now"
3. "Set up a rotation schedule for the Supabase service keys"

**Should NOT trigger:**
1. "Build the authentication flow for my app" — that's an application build → kyle-vibe-coding
2. "How should I architect secrets management for my agent system?" — design/architecture question, not lifecycle ops (this skill runs rotation, audit, and revocation — not architecture)

---

## When to Use / When NOT

**Use when:** "the Anthropic key might be leaked, rotate it" (emergency revocation path). "run the quarterly credential audit for our production stack" (inventory and schedule review).

**Do NOT use when** — "write a login form with Supabase auth" — that is a build; route to kyle-vibe-coding.

# Credential Lifecycle Management

Credentials accumulate silently. A production system that started with
three API keys typically has thirty within a year. This skill covers
the discipline of knowing what exists, rotating it regularly, and
revoking it when no longer needed.

---

## Current Credential Inventory (Template)

Run this audit quarterly. Update the table in Notion after each pass.

| Service | Credential type | Location in stack | Rotation schedule | Last rotated |
|---|---|---|---|---|
| Anthropic API | API key | Vercel env + n8n | 90 days | — |
| Supabase secret key (or legacy service_role) | API key | Vercel env + n8n | 180 days | — |
| Supabase publishable key (or legacy anon) | Public key | Frontend code | Annual | — |
| n8n webhook secrets | Shared secret | n8n + source systems | 90 days | — |
| Base44 Bearer token | Short-lived token | n8n credential store | 30 days | — |
| HubSpot API key | API key | n8n + Clay | 90 days | — |
| Apollo.io API key | API key | n8n | 90 days | — |
| Datadog API key | API key | Vercel drain + code | 180 days | — |
| PostHog project key | API key | Frontend + backend | Annual | — |
| MCP server tokens | Varies | Claude project config | Per provider | — |

---

## Rotation Procedures by Service

### Anthropic API Key

1. platform.claude.com → API Keys → Create new key
2. Name it: `anthropic-prod-YYYY-MM` (date-stamped, same pattern as the naming convention below)
3. Update in Vercel: project → Settings → Environment Variables, then redeploy. A running
   deployment keeps the old value until it is redeployed
4. Update in n8n: Credentials → find Anthropic credential → update key
5. Test the new key through both the new Vercel deployment and the updated n8n workflow
6. Delete the old key in the Claude Console
7. Update the inventory table with rotation date

### Supabase Secret Key (and legacy service_role)

Source: [Rotate a leaked API key](https://supabase.com/docs/guides/security/rotate-leaked-api-keys),
read 2026-12-31. Supabase is deprecating the `anon` and `service_role` keys in early 2027,
so rotate a legacy key into a new secret key.

**If the key leaked**, start with the Emergency Revocation Procedure below, then do steps 1 to 4
here to restore service. For a secret key, revoking means deleting it. For a legacy `service_role`
key it takes three moves, without waiting for a client release: rotate to a new JWT signing key,
deactivate the legacy keys, then revoke the legacy JWT secret. Anything that still trusts that
secret accepts the leaked key until you do. Expect apps that still use the `anon` key to stop
working, and people to be signed out. Supabase's
[JWT signing keys guide](https://supabase.com/docs/guides/auth/signing-keys) has the screens.

**For a planned rotation:**

1. Supabase Dashboard → Settings → API Keys → create a new secret key
2. Update every service that uses the old key:
   - Vercel environment variables (all environments), then redeploy each one
   - n8n Supabase credential
   - Edge Functions: set the new key as a function secret first, remove any hardcoded fallback,
     then redeploy each changed function
3. If you will deactivate the legacy keys, first move browser and mobile clients from the `anon`
   key to a publishable key. Deactivating turns off both `anon` and `service_role`.
4. Verify connectivity with a test query from each service, on the redeployed versions
5. Delete the old secret key, or deactivate the legacy keys. Deleting a secret key cannot be undone.

### n8n Webhook Secrets

1. In the source system (Slack, HubSpot, etc.): regenerate the signing secret
2. In n8n: open each webhook node that uses this secret → update verification
3. Test by triggering the webhook from the source system
4. Confirm the old secret is deactivated in the source system

### Base44 Bearer Token

See `operating-n8n-production` Section 1 for the full Base44 procedure.
Short version: Base44 Settings → API → Generate Token → update n8n credential.

---

## Emergency Revocation Procedure

If a credential may be compromised (leaked in logs, committed to git,
sent in an email):

**Within 5 minutes:**
1. Note the time of potential exposure
2. Revoke it now in the issuing service and accept the outage. This is the default: a log, an email
   or a commit that anyone else can read counts as exposed
3. Only if you can show that nobody else could have seen it, create and deploy the replacement
   first, then revoke the old key in the same session

**Within 30 minutes:**
1. Generate the replacement credential, if step 3 above has not done so
2. Update all services using that credential, and redeploy the ones on Vercel
   and any changed Edge Function
3. Verify all services are functioning with the new credential
4. Review access logs in the issuing service for suspicious usage during
   the exposure window

**Within 24 hours:**
1. Document the incident: when was it exposed, how, what data was accessible
2. Determine if any downstream services were affected
3. If client data was potentially accessible: follow your breach notification
   obligation timeline (varies by contract and jurisdiction)

---

## Detecting Credential Sprawl

Signs you have a sprawl problem:
- You're not sure which services use which keys
- Keys exist in the issuing service that aren't in your inventory
- Multiple keys for the same service with no clear ownership

**Audit procedure:**
1. List all API keys in each issuing service dashboard
2. Cross-reference against your inventory table
3. For any key not in the inventory: identify where it's used or revoke it
4. For any inventory entry with no matching key: it may have been deleted
   without proper replacement — verify the service is functioning

**Naming convention going forward:**
`{service}-{environment}-{YYYY-MM}`
Example: `anthropic-prod-2026-06`

This makes it immediately obvious what each key is for, whether it's
production or staging, and when it was created.

---

## Quarterly Credential Review (30 minutes)

1. Pull the inventory table from Notion
2. Flag all credentials past their rotation date
3. Flag all credentials with "last rotated: unknown"
4. For each flagged credential: schedule a rotation this week
5. Audit each issuing service for keys not in inventory
6. Revoke anything unused for 90+ days

---

## Self-Verification

- [ ] Credential inventory table exists and is accessible
- [ ] Every credential has a rotation schedule and last-rotated date
- [ ] Emergency revocation procedure is known (not just documented)
- [ ] Quarterly review is on the calendar
- [ ] No credentials are stored in code repositories or chat history

---

## CLAIMS
- Revocation precedes replacement whenever anyone else could have seen the key: the risk
  outweighs a brief outage. A routine rotation puts the replacement live first
- Date-stamped key naming reveals rotation age without needing a separate
  tracking system

## COUNTEREXAMPLE
- Deactivating Supabase's legacy keys turns off `anon` and `service_role`
  together; for production apps with shipped clients, this requires a
  coordinated rollout rather than a simple swap

## CONTRADICTIONS
- Frequent rotation improves security but increases operational burden;
  the 90-day default is a balance — higher-risk credentials (admin access,
  billing) warrant 30-day schedules regardless of inconvenience


## FAIL Conditions

Named failure modes for this skill. Each is a hard stop, not a warning.

- **Rotating a key before enumerating every consumer (Vercel env, n8n, Clay, etc.)** → live workflow breaks on its next run — enumerate consumers from the inventory table, stage the new key alongside the old, cut over, then revoke the old after one verified run.
- **Leaving an exposed key live while its replacement is built** → an attacker keeps access. Revoke first and accept the outage. Replace first only for a routine rotation, or when nobody else could have seen the key.
- **Echoing a real secret value into chat, a ticket, or a commit** → secret disclosure — reference credentials by name and location only; if a value was exposed, treat it as compromised and rotate.
- **Rotating a shared key (Supabase service key used by both Vercel and n8n) in one place only** → partial outage — update all locations together and smoke-test each before closing.
- **Treating the public Supabase anon key as a secret, or placing service_role client-side** → wasted effort or catastrophic exposure — service_role is server-only; anon key is safe in the frontend.
- **Skipping post-rotation verification** → silent auth failures surface hours later — run one authenticated call per consumer and confirm success before the task is done.

