import { describe, expect, it } from "vitest";
import { SAMPLE_TRANSCRIPT } from "./types";

describe("types utilities", () => {
  it("exposes a frozen sample transcript", () => {
    expect(SAMPLE_TRANSCRIPT.text).toBe("Sample");
    expect(Object.isFrozen(SAMPLE_TRANSCRIPT)).toBe(true);
  });
});
