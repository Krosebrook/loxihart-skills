# Core Templates

## Supabase Client

The one place the client gets constructed: `src/lib/supabase.ts`

```ts
import { createClient } from '@supabase/supabase-js'

export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL,
  // The fallback is for legacy projects; drop it once they use a publishable key.
  import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY || import.meta.env.VITE_SUPABASE_ANON_KEY
)
```

## Auth State

Track auth state with `onAuthStateChange`, never a one-time read on mount:

```ts
useEffect(() => {
  let latest = 0
  const loadClaims = () => {
    const request = ++latest
    supabase.auth.getClaims().then(({ data }) => {
      // Only the newest call counts, so a slow one cannot bring back a signed-out user.
      if (request === latest) setClaims(data?.claims ?? null)
    })
  }
  loadClaims()
  const { data: { subscription } } = supabase.auth.onAuthStateChange(() => {
    latest++ // any call already running is now out of date
    // Deferred, so no auth call runs while the client is still handling the event.
    setTimeout(loadClaims, 0)
  })
  return () => subscription.unsubscribe()
}, [])
```

## RLS Policies

Enable RLS before the first query, on every table:

```sql
alter table public.projects enable row level security;

create policy "owner can read own rows" on public.projects
  for select to authenticated using ((select auth.uid()) = owner_id);

create policy "owner can insert own rows" on public.projects
  for insert to authenticated with check ((select auth.uid()) = owner_id);
```

A policy that reads right on paper and a policy the publishable/anon key can actually
only see through are two different claims. Probe with that key before trusting
either.

## Environment Variables

`.env.example`:

```
VITE_SUPABASE_URL=
VITE_SUPABASE_PUBLISHABLE_KEY=
VITE_POSTHOG_KEY=
VITE_POSTHOG_HOST=https://us.i.posthog.com
```

Only browser-safe values go here. Server secrets such as `RESEND_API_KEY` and
`STRIPE_SECRET_KEY` are Worker secrets (below); list their names in `.dev.vars.example`.

## PostHog

Initialize once at the app root, before the first custom event:

```ts
import posthog from 'posthog-js'
posthog.init(import.meta.env.VITE_POSTHOG_KEY, { api_host: import.meta.env.VITE_POSTHOG_HOST })
```

## Cloudflare Worker Secrets

Never `.env`, never `wrangler.toml`:

```bash
npx wrangler secret put STRIPE_SECRET_KEY
```

Local dev only: `.dev.vars` (gitignored, same rule as `.env`).
