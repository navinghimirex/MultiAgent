'use client';

import { Fragment, useMemo } from "react";
import { StatusBadge } from "@/components/StatusBadge";
import { useTranscriptStream } from "@/hooks/useTranscriptStream";
import type { TranscriptEvent } from "@/lib/types";

type Props = {
  endpoint?: string;
};

export function formatTimestamp(seconds: number) {
  const minutes = Math.floor(seconds / 60);
  const remaining = seconds - minutes * 60;
  return `${minutes.toString().padStart(2, "0")}:${remaining.toFixed(1).padStart(4, "0")}`;
}

function PastSegments({ segments }: { segments: TranscriptEvent[] }) {
  return (
    <div className="flex w-full flex-col gap-2 text-left text-lg text-zinc-200/70">
      {segments.map((segment) => (
        <div
          className="flex items-baseline gap-3 rounded-xl bg-black/30 px-4 py-3 backdrop-blur"
          key={`${segment.start}-${segment.end}`}
        >
          <span className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
            {formatTimestamp(segment.start)}
          </span>
          <span className="text-zinc-200">{segment.text}</span>
        </div>
      ))}
    </div>
  );
}

export function TranscriptCanvas({ endpoint }: Props) {
  const { status, segments } = useTranscriptStream(endpoint);
  const [active, history] = useMemo(() => {
    const current = segments.at(-1) ?? null;
    let history: TranscriptEvent[] = [];
    if (segments.length > 1) {
      history = segments.slice(0, -1).slice(-5).reverse();
    }
    if (!current) {
      history = [];
    }
    return [current, history];
  }, [segments]);
  return (
    <div className="relative flex h-full w-full flex-col gap-12 overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-slate-900 via-slate-950 to-black p-10 text-white shadow-2xl">
      <div className="flex items-center justify-between">
        <div className="space-y-1">
          <h1 className="text-2xl font-semibold tracking-tight text-white/80 sm:text-3xl">
            Live Transcription
          </h1>
          <p className="text-sm text-zinc-400">
            Capturing audio from Raspberry&nbsp;Pi and streaming with Whisper.
          </p>
        </div>
        <StatusBadge status={status} />
      </div>

      <div className="flex min-h-[220px] flex-col justify-center rounded-3xl border border-white/10 bg-white/5 p-8 shadow-inner backdrop-blur-sm">
        {active ? (
          <Fragment>
            <span className="text-sm uppercase tracking-[0.5em] text-white/40">Current</span>
            <p className="mt-4 text-balance text-4xl font-medium leading-tight text-white md:text-5xl">
              {active.text}
            </p>
            <div className="mt-6 flex items-center gap-6 text-sm text-zinc-300/80">
              <span>{formatTimestamp(active.start)}</span>
              <span>Confidence {(active.confidence * 100).toFixed(1)}%</span>
              {active.speaker && <span>Speaker {active.speaker}</span>}
            </div>
          </Fragment>
        ) : (
          <div className="flex h-full flex-col items-center justify-center gap-6 text-center">
            <div className="h-16 w-16 animate-pulse rounded-full border-2 border-dashed border-white/30 p-6">
              <div className="h-full w-full rounded-full bg-white/20" />
            </div>
            <div>
              <p className="text-xl font-semibold text-white/70">Waiting for audio...</p>
              <p className="text-sm text-zinc-400">
                Start speaking into the paired microphone to see live captions.
              </p>
            </div>
          </div>
        )}
      </div>

      <div className="flex-1 overflow-y-auto pr-2">
        <PastSegments segments={history} />
      </div>
    </div>
  );
}






