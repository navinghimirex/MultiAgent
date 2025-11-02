import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { GET } from "../route";

const encoder = new TextEncoder();

describe("transcript route", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("proxies upstream SSE stream", async () => {
    const chunks = [encoder.encode("data: hello\n\n"), encoder.encode("data: done\n\n")];
    let index = 0;
    const stream = new ReadableStream<Uint8Array>({
      pull(controller) {
        if (index >= chunks.length) {
          controller.close();
          return;
        }
        controller.enqueue(chunks[index]);
        index += 1;
      },
    });

    (fetch as unknown as ReturnType<typeof vi.fn>).mockResolvedValue({
      body: stream,
    });

    const response = await GET();
    expect(response.headers.get("Content-Type")).toBe("text/event-stream");
    const reader = response.body?.getReader();
    expect(reader).toBeTruthy();
    const first = await reader!.read();
    expect(new TextDecoder().decode(first.value)).toContain("hello");
    const second = await reader!.read();
    expect(second.done).toBe(false);
    const third = await reader!.read();
    expect(third.done).toBe(true);
    await reader!.cancel();
  });

  it("returns 502 when upstream missing", async () => {
    (fetch as unknown as ReturnType<typeof vi.fn>).mockResolvedValue({
      body: null,
    });
    const response = await GET();
    expect(response.status).toBe(502);
  });
});
