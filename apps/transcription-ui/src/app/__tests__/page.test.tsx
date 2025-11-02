import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("@/components/TranscriptCanvas", () => ({
  TranscriptCanvas: () => <div data-testid="transcript-canvas" />,
}));

import Home from "../page";

describe("Home page", () => {
  it("renders hero copy and canvas", () => {
    render(<Home />);
    expect(screen.getByText(/Realtime captions/)).toBeInTheDocument();
    expect(screen.getByTestId("transcript-canvas")).toBeInTheDocument();
  });
});
