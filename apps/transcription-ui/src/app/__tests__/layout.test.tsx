import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("next/font/google", () => ({
  Geist: () => ({ variable: "--font-geist-sans" }),
  Geist_Mono: () => ({ variable: "--font-geist-mono" }),
}));
import RootLayout, { metadata } from "../layout";

describe("RootLayout", () => {
  it("exports metadata", () => {
    expect(metadata.title).toBe("Realtime Transcription");
  });

  it("renders children", () => {
    render(
      <RootLayout>
        <span>child</span>
      </RootLayout>,
    );
    expect(screen.getByText("child")).toBeInTheDocument();
  });
});
