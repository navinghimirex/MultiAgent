import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

const state = {
  status: "online" as const,
  segments: [
    { text: "First line", confidence: 0.8, start: 0, end: 1 },
    { text: "Active line", confidence: 0.9, start: 1, end: 2, speaker: "A" },
  ],
};

vi.mock("@/hooks/useTranscriptStream", () => ({
  useTranscriptStream: () => state,
}));

import { TranscriptCanvas, formatTimestamp } from "../TranscriptCanvas";

describe("TranscriptCanvas", () => {
  it("renders active transcript and history", () => {
    render(<TranscriptCanvas />);
    expect(screen.getByText("Live")).toBeInTheDocument();
    expect(screen.getByText("Active line")).toBeInTheDocument();
    expect(screen.getByText("First line")).toBeInTheDocument();
  });

  it("shows waiting state when no segments", () => {
    state.segments = [];
    render(<TranscriptCanvas />);
    expect(screen.getByText(/Waiting for audio/)).toBeInTheDocument();
    state.segments = [
      { text: "First line", confidence: 0.8, start: 0, end: 1 },
      { text: "Active line", confidence: 0.9, start: 1, end: 2, speaker: "A" },
    ];
  });

  it("renders without history for single segment", () => {
    state.segments = [{ text: "Solo", confidence: 0.7, start: 2, end: 3 }];
    render(<TranscriptCanvas />);
    expect(screen.queryByText(/Solo/)).toBeInTheDocument();
    state.segments = [
      { text: "First line", confidence: 0.8, start: 0, end: 1 },
      { text: "Active line", confidence: 0.9, start: 1, end: 2, speaker: "A" },
    ];
  });
  it("formats timestamps", () => {
    expect(formatTimestamp(65.2)).toBe("01:05.2");
  });
});

