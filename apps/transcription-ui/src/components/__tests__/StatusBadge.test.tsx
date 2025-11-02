import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../StatusBadge";

describe("StatusBadge", () => {
  it("renders copy for each status", () => {
    render(
      <>
        <StatusBadge status="connecting" />
        <StatusBadge status="online" />
        <StatusBadge status="offline" />
      </>,
    );
    expect(screen.getByText(/Connecting/)).toBeInTheDocument();
    expect(screen.getByText(/Live/)).toBeInTheDocument();
    expect(screen.getByText(/Offline/)).toBeInTheDocument();
  });
});
