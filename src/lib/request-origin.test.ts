import { afterEach, describe, expect, it } from "vitest";
import { isRequestOriginAllowed } from "./request-origin";

const REQUEST_URL = "https://oracle.example.com/api/chat";

function requestAt(url: string): Request {
  return new Request(url, { method: "POST" });
}

describe("isRequestOriginAllowed", () => {
  const originalAllowedOrigins = process.env.ALLOWED_ORIGINS;

  afterEach(() => {
    process.env.ALLOWED_ORIGINS = originalAllowedOrigins;
  });

  it("allows a same-origin call", () => {
    expect(
      isRequestOriginAllowed(requestAt(REQUEST_URL), "https://oracle.example.com"),
    ).toBe(true);
  });

  it("rejects a cross-origin call when ALLOWED_ORIGINS is unset", () => {
    delete process.env.ALLOWED_ORIGINS;
    expect(
      isRequestOriginAllowed(requestAt(REQUEST_URL), "https://attacker.example"),
    ).toBe(false);
  });

  it("allows a cross-origin call explicitly listed in ALLOWED_ORIGINS", () => {
    process.env.ALLOWED_ORIGINS = "https://embed.example.com, https://widget.example.com";
    expect(
      isRequestOriginAllowed(requestAt(REQUEST_URL), "https://widget.example.com"),
    ).toBe(true);
  });

  it("rejects a cross-origin call not listed in ALLOWED_ORIGINS", () => {
    process.env.ALLOWED_ORIGINS = "https://embed.example.com";
    expect(
      isRequestOriginAllowed(requestAt(REQUEST_URL), "https://attacker.example"),
    ).toBe(false);
  });
});
