import { describe, it, expect } from "vitest";
import {
  isAllowedModel,
  isAllowedOrigin,
  parseBearer,
  safeEqual,
  validateChatBody,
  corsHeaders,
  parseOrigins,
  isProvider,
} from "../src/lib";

describe("model allowlist", () => {
  it("accepts a current allowed model", () => {
    expect(isAllowedModel("anthropic", "claude-sonnet-5-6")).toBe(true);
    expect(isAllowedModel("anthropic", "claude-haiku-5-5")).toBe(true);
    expect(isAllowedModel("openai", "gpt-6-luna")).toBe(true);
  });
  it("rejects retired models and non-strings", () => {
    expect(isAllowedModel("google", "gemini-1.5-flash")).toBe(false);
    expect(isAllowedModel("anthropic", "claude-sonnet-4-20250514")).toBe(false);
    expect(isAllowedModel("anthropic", 123 as unknown)).toBe(false);
    expect(isAllowedModel("openai", "gpt-5-ultra")).toBe(false);
  });
});

describe("origin allowlist", () => {
  const allowed = ["https://tools.loxihart.com"];
  it("reflects only allowlisted origins", () => {
    expect(isAllowedOrigin("https://tools.loxihart.com", allowed)).toBe(true);
    expect(isAllowedOrigin("https://evil.example", allowed)).toBe(false);
    expect(isAllowedOrigin(null, allowed)).toBe(false);
  });
  it("cors omits ACAO for a disallowed origin", () => {
    expect(corsHeaders("https://evil.example", allowed)["Access-Control-Allow-Origin"]).toBeUndefined();
    expect(corsHeaders("https://tools.loxihart.com", allowed)["Access-Control-Allow-Origin"]).toBe(
      "https://tools.loxihart.com"
    );
  });
});

describe("bearer parse + constant-time compare", () => {
  it("parses a bearer token", () => {
    expect(parseBearer("Bearer abc123")).toBe("abc123");
    expect(parseBearer(null)).toBe(null);
    expect(parseBearer("Basic xyz")).toBe(null);
  });
  it("safeEqual is correct and length-safe", () => {
    expect(safeEqual("secret", "secret")).toBe(true);
    expect(safeEqual("secret", "secreu")).toBe(false);
    expect(safeEqual("a", "ab")).toBe(false);
  });
});

describe("body validation", () => {
  it("rejects a disallowed model", () => {
    expect(validateChatBody("anthropic", { model: "gpt-6-luna", messages: [] }, 4096).ok).toBe(false);
  });
  it("rejects over-cap max_tokens", () => {
    expect(
      validateChatBody("anthropic", { model: "claude-sonnet-5-6", max_tokens: 999999, messages: [] }, 4096).ok
    ).toBe(false);
  });
  it("caps max_completion_tokens as well as max_tokens", () => {
    const body = { model: "gpt-6-luna", messages: [] };
    expect(validateChatBody("openai", { ...body, max_completion_tokens: 999999 }, 4096).ok).toBe(false);
    expect(validateChatBody("openai", { ...body, max_tokens: 10, max_completion_tokens: 999999 }, 4096).ok).toBe(false);
    expect(validateChatBody("openai", { ...body, max_completion_tokens: 2000 }, 4096).ok).toBe(true);
  });
  it("closes the other ways around the cap", () => {
    const openai = { model: "gpt-6-luna", messages: [] };
    const google = { model: "gemini-3.8-flash", contents: [] };
    expect(validateChatBody("openai", openai, 4096).ok).toBe(false);
    expect(validateChatBody("google", google, 4096).ok).toBe(false);
    expect(validateChatBody("openai", { ...openai, max_tokens: 10, n: 100 }, 4096).ok).toBe(false);
    expect(validateChatBody("openai", { ...openai, max_tokens: 10 }, NaN).ok).toBe(false);
    expect(
      validateChatBody(
        "google",
        { ...google, generationConfig: { maxOutputTokens: 10 }, generation_config: { max_output_tokens: 999999 } },
        4096
      ).ok
    ).toBe(false);
    expect(
      validateChatBody("google", { ...google, generationConfig: { maxOutputTokens: 10, max_output_tokens: 999999 } }, 4096).ok
    ).toBe(false);
    expect(
      validateChatBody("google", { ...google, generationConfig: { maxOutputTokens: 10, candidateCount: 8 } }, 4096).ok
    ).toBe(false);
  });
  it("rejects OpenAI's limit name on an anthropic body", () => {
    const body = { model: "claude-sonnet-5-6", messages: [], max_completion_tokens: 300 };
    expect(validateChatBody("anthropic", body, 4096).ok).toBe(false);
    // Also when a valid max_tokens is there, so only the wrong name can be the reason.
    expect(validateChatBody("anthropic", { ...body, max_tokens: 300 }, 4096).ok).toBe(false);
  });
  it("accepts a valid anthropic body", () => {
    expect(
      validateChatBody(
        "anthropic",
        { model: "claude-sonnet-5-6", max_tokens: 300, messages: [{ role: "user", content: "hi" }] },
        4096
      ).ok
    ).toBe(true);
  });
  it("requires contents[] for google and enforces its token cap", () => {
    expect(
      validateChatBody(
        "google",
        { model: "gemini-3.8-flash", generationConfig: { maxOutputTokens: 2000 } },
        4096
      ).ok
    ).toBe(false);
    expect(
      validateChatBody(
        "google",
        { model: "gemini-3.8-flash", contents: [], generationConfig: { maxOutputTokens: 2000 } },
        4096
      ).ok
    ).toBe(true);
    expect(
      validateChatBody(
        "google",
        { model: "gemini-3.8-flash", contents: [], generationConfig: { maxOutputTokens: 99999 } },
        4096
      ).ok
    ).toBe(false);
  });
});

describe("misc helpers", () => {
  it("parseOrigins splits + trims + drops empties", () => {
    expect(parseOrigins("a, b ,c")).toEqual(["a", "b", "c"]);
    expect(parseOrigins(undefined)).toEqual([]);
    expect(parseOrigins("")).toEqual([]);
  });
  it("isProvider guards the union", () => {
    expect(isProvider("anthropic")).toBe(true);
    expect(isProvider("google")).toBe(true);
    expect(isProvider("bogus")).toBe(false);
  });
});
