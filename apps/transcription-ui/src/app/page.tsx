import { TranscriptCanvas } from "@/components/TranscriptCanvas";

export default function Home() {
  return (
    <div className="relative min-h-screen w-full overflow-hidden bg-slate-950 px-4 py-8 font-sans sm:px-10 sm:py-12">
      <div className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(circle_at_top,_rgba(59,130,246,0.25),_transparent_55%),radial-gradient(circle_at_bottom,_rgba(14,165,233,0.2),_transparent_45%)]" />
      <div className="mx-auto max-w-6xl">
        <div className="mb-8 text-left text-white/70">
          <h2 className="text-sm uppercase tracking-[0.6em] text-sky-300/80">Transcribe</h2>
          <h1 className="mt-4 text-4xl font-semibold tracking-tight text-white md:text-5xl">
            Realtime captions that feel cinematic.
          </h1>
          <p className="mt-3 max-w-2xl text-base text-zinc-300/80">
            Audio streams in from your Bluetooth microphone via Raspberry&nbsp;Pi,
            transcribed with Whisper, and rendered live in this immersive view.
          </p>
        </div>
        <div className="h-[70vh] min-h-[520px]">
          <TranscriptCanvas />
        </div>
      </div>
    </div>
  );
}
