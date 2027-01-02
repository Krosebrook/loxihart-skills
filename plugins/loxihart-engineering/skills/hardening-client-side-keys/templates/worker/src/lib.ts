// lox-llm-proxy — pure, side-effect-free helpers.
// Deliberately free of any Workers-runtime types so these run under plain Vitest.

export type ProviderId = "anthropic" | "openai" | "google";

// Allowlist of model IDs the proxy will forward. Anything else is rejected 400.
// Keeps a leaked origin/token from being used to call arbitrary expensive models,
// and is the single source of truth for the model-deprecation fix
// (claude-sonnet-4-20250514 is intentionally absent — it was retired 2026-06-15).
// IDs checked 2027-01-01 against each provider's deprecation page. Re-check on every
// release: gpt-4o and gpt-4o-mini shut down 2027-01-14, so they are left out, and
// gemini-2.5-flash is served only to accounts that already use it.
export const ALLOWED_MODELS: Record<ProviderId, readonly string[]> = {
  anthropic: [
    "claude-sonnet-5-6",
    "claude-sonnet-5-5",
    "claude-sonnet-5",
    "claude-sonnet-4-6",
    "claude-haiku-5-5",
    "claude-haiku-4-5-20251001",
    "claude-opus-5-6",
    "claude-opus-5-5",
    "claude-opus-4-8",
  ],
  openai: ["gpt-6-luna"],
  google: ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash"],
};

export function isProvider(x: string): x is ProviderId {
  return x === "anthropic" || x === "openai" || x === "google";
}

export function isAllowedModel(provider: ProviderId, model: unknown): boolean {
  return typeof model === "string" && ALLOWED_MODELS[provider].includes(model);
}

export function isAllowedOrigin(origin: string | null, allowed: string[]): boolean {
  if (!origin) return false;
  return allowed.includes(origin);
}

export function parseBearer(authHeader: string | null): string | null {
  if (!authHeader) return null;
  const m = /^Bearer\s+(.+)$/i.exec(authHeader.trim());
  return m ? m[1].trim() : null;
}

// Length-safe, constant-time-ish comparison to avoid a trivial timing oracle
// on the shared server-to-server token.
export function safeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let out = 0;
  for (let i = 0; i < a.length; i++) out |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return out === 0;
}

export interface ValidationResult {
  ok: boolean;
  error?: string;
}

// Provider-native body shape check + model allowlist + output cap.
// The cap fails closed: a limit is required, other spellings of it are refused, and
// so is asking for several answers at once, which multiplies the output.
export function validateChatBody(
  provider: ProviderId,
  body: unknown,
  maxTokensCap: number
): ValidationResult {
  if (body == null || typeof body !== "object") {
    return { ok: false, error: "body must be a JSON object" };
  }
  const b = body as Record<string, unknown>;

  if (!isAllowedModel(provider, b.model)) {
    return { ok: false, error: `model not allowed for ${provider}` };
  }

  if (!Number.isFinite(maxTokensCap) || maxTokensCap <= 0) {
    return { ok: false, error: "proxy output cap misconfigured" };
  }

  let limits: unknown[];
  if (provider === "google") {
    const config = (b.generationConfig ?? {}) as Record<string, unknown>;
    if (
      b.generation_config !== undefined ||
      config.max_output_tokens !== undefined ||
      config.candidate_count !== undefined
    ) {
      return { ok: false, error: "use generationConfig with camelCase field names" };
    }
    if (config.candidateCount != null && config.candidateCount !== 1) {
      return { ok: false, error: "only one candidate per request" };
    }
    limits = [config.maxOutputTokens];
  } else {
    if (b.n != null && b.n !== 1) return { ok: false, error: "only one choice per request" };
    if (provider === "anthropic" && b.max_completion_tokens !== undefined) {
      return { ok: false, error: "use max_tokens for anthropic" };
    }
    // OpenAI accepts two names for the same limit, so both must respect the cap.
    limits = [b.max_tokens, b.max_completion_tokens];
  }
  limits = limits.filter((x) => x != null);
  if (limits.length === 0) return { ok: false, error: "an output token limit is required" };
  for (const limit of limits) {
    if (typeof limit !== "number" || !Number.isInteger(limit) || limit < 0) {
      return { ok: false, error: "invalid output token limit" };
    }
    if (limit > maxTokensCap) {
      return { ok: false, error: `output token limit exceeds cap ${maxTokensCap}` };
    }
  }

  if ((provider === "anthropic" || provider === "openai") && !Array.isArray(b.messages)) {
    return { ok: false, error: "messages[] required" };
  }
  if (provider === "google" && !Array.isArray(b.contents)) {
    return { ok: false, error: "contents[] required" };
  }
  return { ok: true };
}

export function corsHeaders(origin: string | null, allowed: string[]): Record<string, string> {
  const h: Record<string, string> = {
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, CF-Turnstile-Token",
    "Access-Control-Max-Age": "86400",
    Vary: "Origin",
  };
  if (isAllowedOrigin(origin, allowed)) {
    h["Access-Control-Allow-Origin"] = origin as string;
  }
  return h;
}

export function parseOrigins(raw: string | undefined): string[] {
  if (!raw) return [];
  return raw.split(",").map((s) => s.trim()).filter(Boolean);
}
