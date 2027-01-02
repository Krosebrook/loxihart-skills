---
name: operating-n8n-production
metadata:
  version: "2.2.0"
description: >
  Manages n8n workflow automation in production — credential management,
  execution monitoring, error handling, workflow versioning, worker health,
  and blocked workflow recovery. Covers the Base44 Bearer credentials pattern
  and the SCH-02 lane field fix. Uses n8n tools when the session has them and
  the n8n editor when it does not. Use when
  running n8n in production, fixing blocked or failing workflows, rotating
  n8n credentials, monitoring execution logs, handling silent workflow
  failures, diagnosing n8n errors, setting up error alerting, managing
  workflow versions, or debugging n8n integration with Supabase or Base44.
  Also triggers on: n8n down, workflow not running, credential expired,
  execution failed, n8n cloud vs self-hosted, n8n webhook error.
allowed-tools: Read Write Bash
disable-model-invocation: false
---

# n8n Production Operations

Covers the operational layer between building workflows and keeping them
running reliably. Building is covered in `workflow-automation` and
`ai-agents-workflow`. This skill takes over after the workflow ships.

---

## DEPENDENCY_DECLARATION

```yaml
tools_required:
  - name: n8n
    status: check this session's tool list every time
    fallback: the n8n editor at https://[YOUR-N8N-HOST]
FAIL_IF:
  - No n8n tools in the session → say so and give the editor steps from the section below.
  - An n8n tool returns an auth or connection error → report the exact error, then give the editor steps.
  - The host is unknown → ask for it. Never guess a host name.
```

**When FAIL_IF fires:** do NOT simulate, guess, or fabricate tool responses. Hand over the
editor steps for the requested operation instead.

**Always, whenever you use an n8n tool:**
- Read freely: search workflows, read executions, read version history.
- Ask before anything that changes the instance or the outside world: editing,
  publishing, unpublishing, restoring a version, or running a workflow that sends,
  pays or writes. State the workflow and the change first, then read it back after.
- Credential values are entered by a person in the n8n editor. Never ask for one in
  chat and never pass one through a tool call.

---

## Decision Tree

```
What do you need?
  │
  ├─ Fix a blocked workflow (Base44, SCH-02, or credential error)
  │    → Section 1: Blocked Workflow Recovery
  │
  ├─ A workflow failed silently — nothing ran, no error
  │    → Section 2: Silent Failure Diagnosis
  │
  ├─ Set up monitoring so failures surface automatically
  │    → Section 3: Error Alerting Setup
  │
  ├─ Rotate or audit credentials
  │    → Section 4: Credential Management
  │
  ├─ Version or backup workflows before a change
  │    → Section 5: Workflow Versioning
  │
  └─ Worker is slow, hanging, or unresponsive
       → Section 6: Worker Health
```

---

## Section 1: Blocked Workflow Recovery

### The Base44 Bearer Credentials Problem

**Symptom:** Workflows calling Base44 APIs return 401 Unauthorized or
silently fail without execution. Affects every workflow that calls the
app through that credential.

**Root cause:** Base44 uses short-lived Bearer tokens, not static API keys.
n8n credential stores treat these as static credentials. When the token
expires, every workflow using that credential fails at the HTTP Request node.

**Fix:**

1. In Base44, navigate to Settings → API → Generate Token
2. Copy the new Bearer token
3. In n8n: **https://[YOUR-N8N-HOST] → Credentials** → find
   `Base44 Bearer` credential → Edit
4. Update the Authorization header value: `Bearer <new_token>`
5. Save. Run the simplest affected workflow manually to confirm.
6. Set a calendar reminder to rotate this token on its expiry schedule.
   If Base44 doesn't show an expiry, rotate every 30 days.

**Prevention:** Add a workflow that tests the Base44 credential weekly
and sends a Slack/email notification before it expires. Wire it to the
Error Alerting setup in Section 3.

### The SCH-02 Lane Field Problem

**Symptom:** Scheduling or routing workflows fail at a Set node or
Switch node with a field reference error or undefined value.

**Root cause:** The `lane` field used in SCH-02 routing logic references
a data path that doesn't exist in the current execution context — either
the upstream node changed its output schema, or the field was renamed.

**Fix:**

1. Open the failing workflow at:
   **https://[YOUR-N8N-HOST] → Workflows → [failing workflow name]**
2. Open the SCH-02 Switch node
3. Check each condition's field reference — look for `{{ $json.lane }}`
   or similar
4. Run the upstream node manually, inspect its output in the panel
5. Update the field reference to match the actual output path
6. Re-test with a manual execution, then publish. Until you publish, the
   schedule keeps running the old version

**Pattern going forward:** Use explicit field mapping nodes (Set nodes)
immediately after any webhook or HTTP Request node to normalize field
names before they're referenced downstream. This prevents schema drift
from breaking routing logic.

---

## Section 2: Silent Failure Diagnosis

Workflows that don't run and produce no error are the hardest to debug.

**Diagnosis checklist:**

1. **Is the workflow published?**
   Navigate to **https://[YOUR-N8N-HOST] → Workflows** → locate
   the workflow → confirm it shows as published. n8n 2.0 replaced the Active
   toggle with Publish and Unpublish, and saving an edit no longer changes what
   runs: production keeps the last published version until you publish again.
   Unpublished workflows ignore triggers entirely.

2. **Is the trigger healthy?**
   - Webhook: visit the webhook URL directly — does n8n respond?
   - Schedule: **Executions tab** → filter by workflow → is there a
     last-run timestamp?
   - Polling: check if the connected service (Gmail, Slack, etc.) has
     authorized the n8n OAuth app recently

3. **Did the execution run but produce nothing visible?**
   Go to **https://[YOUR-N8N-HOST] → Executions** → filter by
   workflow → look for executions with 0 items processed. This indicates
   the trigger fired but the filter/IF node blocked all items.

4. **Is the error swallowed downstream?**
   Check all Error Trigger nodes attached to this workflow. A downstream
   node might be catching and discarding errors silently.

5. **n8n Cloud: Check quota**
   **https://[YOUR-N8N-HOST] → Settings → Usage and Plan**
   n8n Cloud plans have execution limits. A maxed quota silently stops
   new executions from starting.

---

## Section 3: Error Alerting Setup

**Goal:** Every workflow failure surfaces as a notification within 5 minutes.

### The Error Trigger pattern

1. Navigate to **https://[YOUR-N8N-HOST] → Workflows → New Workflow**
2. Add a node of type `Error Trigger`. It catches errors only from workflows
   that name this one as their error workflow, so it covers nothing yet
3. Wire it to a notification node (Slack DM, email, or both)
4. Use this message template:

```
Workflow: {{ $json.workflow.name }}
Error: {{ $json.execution.error.message }}
Node: {{ $json.execution.lastNodeExecuted }}
Time: {{ $now.toLocaleString() }}
Link: {{ $json.execution.url }}
```

5. Name it `Error Handler` and publish it
6. In **every** production workflow: Options → Settings → Error workflow →
   select `Error Handler`. A workflow without this setting fails unseen
7. Test with an automatic run. Manual runs never fire the Error Trigger, so give
   a small scheduled test workflow a step that fails, and select `Error Handler` in its
   own settings too. Publish it, confirm the notification arrives, then unpublish it

Reference: [Error Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.errortrigger),
read 2027-01-01. If the main workflow's own trigger fails, the data holds a
`trigger` object in place of most of `execution`, so the template above shows blanks.

### Per-workflow error handling

For high-criticality workflows (client-facing, payment-related):
- Add a `Try / Catch` pattern: wrap the main logic in a sub-workflow,
  catch failures at the top level, send a specific alert with context
- Include the input data that caused the failure (sanitized of PII)

---

## Section 4: Credential Management

### Credential audit (run quarterly)

1. Navigate to **https://[YOUR-N8N-HOST] → Settings → Credentials**
2. For each credential: note the service, who owns it, last-used date,
   and rotation schedule
3. Flag any credential unused for 90+ days — disable it
4. Flag any credential with no rotation date — add one

### Rotation procedure

For each credential type:
- **OAuth (Google, Slack, HubSpot):** Re-authorize in n8n. The OAuth
  flow refreshes tokens automatically, but explicit re-auth is required
  annually for most providers.
- **API keys (Anthropic, Supabase, Airtable):** Generate a new key in
  the provider → update in n8n → verify with a manual workflow run →
  revoke the old key.
- **Bearer tokens (Base44):** See Section 1.
- **Webhook secrets:** Regenerate in the source system → update in n8n
  → update in all HTTP Request nodes that reference it.

**Never delete a credential before verifying no active workflows use it.**
n8n does not warn you when a credential deletion will break live workflows.

---

## Section 5: Workflow Versioning

n8n keeps a version history, but how far back depends on the plan: the last 24 hours
on every plan, 5 days on Cloud Pro, and full history on Enterprise. Anything you may
need after that window has to be exported.

**Manual versioning procedure (before any significant change):**

1. Navigate to **https://[YOUR-N8N-HOST] → Workflows →
   [workflow name]**
2. Open ⋮ menu → Export → Download JSON
3. Save to `~/drive/n8n-backups/YYYY-MM-DD-workflow-name.json`
4. Make the change
5. Run a manual test execution, and publish once it passes
6. If the test fails: do not publish; import the saved JSON to restore
   (**https://[YOUR-N8N-HOST] → Workflows → Import from File**)

**Naming convention for exports:**
`YYYY-MM-DD_workflow-name_v[major].[minor].json`

Example: `2026-06-06_ff-intake-routing_v2.3.json`

**Inside the window:** open **Workflow history** in the editor to compare, restore or
download an earlier version. Restoring changes the draft; publish it to put it live.

---

## Section 6: Worker Health

### Indicators of an unhealthy worker

- Executions start but never complete (stuck in "running" state)
- Webhook responses become slow (>3s for simple flows)
- Schedule triggers fire late or miss windows
- Memory usage trending up over days without restarts

### n8n Cloud

If executions are stuck:
1. Navigate to **https://[YOUR-N8N-HOST] → Executions**
2. Select stuck execution (shows spinner/running status) → Stop Execution
3. If multiple are stuck: contact n8n support at https://community.n8n.io —
   this often indicates a worker restart is needed on their end.

### Self-hosted n8n

```bash
# Check process health
pm2 status n8n       # if using pm2
docker stats n8n     # if using Docker

# Restart worker (gracefully drains active executions first)
pm2 reload n8n
# or
docker restart n8n

# Check logs for memory or crash patterns
pm2 logs n8n --lines 200
docker logs n8n --tail 200
```

**Recommended:** set a weekly restart schedule during low-traffic hours
to prevent memory accumulation. n8n is stateless between restarts for
all execution data (stored in DB), so restarts are safe.

---

## Self-Verification Checklist

- [ ] **The session's tool list was checked before any live step.**
  FAIL: a live result is reported with no n8n tool in the session → withdraw it
  and give the editor steps.

- [ ] **Base44 Bearer token is valid and has a rotation reminder set.**
  FAIL: A workflow using `Base44 Bearer` credential returns 401 → rotate
  immediately per Section 1.

- [ ] **SCH-02 lane field references match actual upstream output schema.**
  FAIL: Switch node condition references a field not present in upstream
  node output → remap per Section 1.

- [ ] **Error Handler is published, tested, and set on every production workflow.**
  FAIL: it is missing or unpublished, or a production workflow has no Error
  workflow setting → fix per
  Section 3 before any production workflow goes live.

- [ ] **Credential audit has been run in the last 90 days.**
  FAIL: Last audit >90 days ago or no audit date recorded → run per
  Section 4, Credential audit procedure.

- [ ] **All high-criticality workflows have a pre-change export.**
  FAIL: No timestamped JSON backup exists for a workflow before modifying
  it → export first per Section 5.

- [ ] **Worker health has been checked this month.**
  FAIL: Stuck executions present in Executions tab without resolution →
  stop them manually per Section 6.

---

## CLAIMS
- [GENERATED] Base44 uses short-lived Bearer tokens incompatible with n8n's
  static credential model — rotation must be manual until Base44 provides
  OAuth.
- [GENERATED] Schema drift between workflow nodes is the most common cause
  of silent routing failures in n8n; explicit field normalization nodes
  prevent this.
- [GENERATED] A missing n8n connector affects only what Claude can do from the
  session. Published workflows keep running on their own schedules.

## COUNTEREXAMPLE
- The Error Trigger approach catches most failures but not execution timeout
  failures, which produce no error event in n8n's current architecture —
  these require external health checks (e.g., a cron job pinging a
  completion webhook).

## CONTRADICTIONS
- "Test before every change" conflicts with n8n Cloud's execution quota
  limits on lower plans; on quota-constrained plans, prioritize testing
  only the changed path rather than the full workflow.

---

## GAPS / BLINDSPOTS / UNKNOWN-UNKNOWNS

- **Webhook URLs and auth headers are not stored here.** If the n8n editor is down, this
  skill holds no copy of them. Keep that list in your own records.
- **Outages.** Check https://status.n8n.io before debugging a Cloud instance that will not load.
- **Plan limits change.** Check execution quotas and history windows on n8n's pricing page
  before relying on the numbers above.
