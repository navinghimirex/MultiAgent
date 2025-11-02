Realtime transcription visualiser built with Next.js App Router and Tailwind CSS.
It consumes Server-Sent Events from the transcription service and paints an immersive,
full-screen caption wall optimised for studio monitors.

## Development

```bash
npm install
npm run dev
```

The UI expects the transcription backend to expose `GET /events`. Configure the URL
via `TRANSCRIPTION_EVENTS_URL` (defaults to `http://localhost:8000/events`).

## Testing

```bash
npm run lint
npm run test
```

Linting and Vitest both enforce 100% coverage to align with the global project rules.

## Deployment

Use `npm run build` followed by `npm start` for production. The build output is
compatible with Vercel, Docker, or any Node.js 20+ environment.
