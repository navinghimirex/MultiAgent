import { renderHook, act } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  initialState,
  transcriptReducer,
  useTranscriptStream,
} from "./useTranscriptStream";
import type { TranscriptEvent } from "@/lib/types";

class MockEventSource {
  url: string;
  onopen: (() => void) | null = null;
  onmessage: ((event: MessageEvent<string>) => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(url: string) {
    this.url = url;
    MockEventSource.instances.push(this);
  }
  close = vi.fn();
  static instances: MockEventSource[] = [];
}

describe("useTranscriptStream", () => {
  beforeEach(() => {
    MockEventSource.instances = [];
    vi.stubGlobal("EventSource", MockEventSource);
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("handles reducer actions", () => {
    const segment: TranscriptEvent = {
      text: "hello",
      confidence: 0.9,
      start: 0,
      end: 1,
    };
    const afterAppend = transcriptReducer(initialState, { type: "append", segment });
    expect(afterAppend.segments).toHaveLength(1);
    const afterStatus = transcriptReducer(afterAppend, { type: "status", status: "online" });
    expect(afterStatus.status).toBe("online");
    const afterReset = transcriptReducer(afterStatus, { type: "reset" });
    expect(afterReset).toEqual(initialState);
  });

  it("connects and retries on error", () => {
    const { result, unmount } = renderHook(() => useTranscriptStream("/api/test"));
    expect(result.current.status).toBe("connecting");
    const source = MockEventSource.instances[0];
    expect(source.url).toBe("/api/test");
    act(() => {
      source.onopen?.();
    });
    expect(result.current.status).toBe("online");
    act(() => {
      source.onmessage?.({
        data: JSON.stringify({ text: "Hi", confidence: 0.5, start: 0, end: 1 }),
      } as MessageEvent<string>);
    });
    expect(result.current.segments).toHaveLength(1);
    const errorSpy = vi.spyOn(console, "error").mockImplementation(() => {});
    act(() => {
      source.onmessage?.({ data: "bad" } as MessageEvent<string>);
    });
    expect(errorSpy).toHaveBeenCalled();
    errorSpy.mockRestore();
    act(() => {
      source.onerror?.();
    });
    act(() => {
      source.onerror?.();
    });
    expect(result.current.status).toBe("offline");
    act(() => {
      vi.advanceTimersByTime(1500);
    });
    expect(MockEventSource.instances).toHaveLength(2);
    const nextSource = MockEventSource.instances[1];
    act(() => {
      nextSource.onopen?.();
      nextSource.onerror?.();
    });
    unmount();
    act(() => {
      source.onopen?.();
      source.onmessage?.({ data: JSON.stringify({ text: "bye", confidence: 0.3, start: 0, end: 1 }) } as MessageEvent<string>);
      source.onerror?.();
    });
  });
});


