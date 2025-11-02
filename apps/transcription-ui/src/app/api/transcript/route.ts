const EVENTS_URL = process.env.TRANSCRIPTION_EVENTS_URL ?? "http://localhost:8000/events";

export async function GET() {
  const upstream = await fetch(EVENTS_URL, {
    headers: {
      Accept: "text/event-stream",
    },
    cache: "no-store",
  });
  if (!upstream.body) {
    return new Response("Upstream stream unavailable", { status: 502 });
  }

  const reader = upstream.body.getReader();
  const stream = new ReadableStream({
    async pull(controller) {
      const { value, done } = await reader.read();
      if (done) {
        controller.close();
        return;
      }
      if (value) {
        controller.enqueue(value);
      }
    },
  });

  const response = new Response(stream, { status: 200 });
  response.headers.set("Content-Type", "text/event-stream");
  response.headers.set("Cache-Control", "no-cache");
  response.headers.set("Connection", "keep-alive");
  return response;
}



