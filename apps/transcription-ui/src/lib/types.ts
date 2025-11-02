export type TranscriptEvent = {
  text: string;
  confidence: number;
  start: number;
  end: number;
  speaker?: string | null;
};

export type ConnectionStatus = "connecting" | "online" | "offline";

export const SAMPLE_TRANSCRIPT: TranscriptEvent = Object.freeze({
  text: "Sample",
  confidence: 1,
  start: 0,
  end: 0,
  speaker: null,
});
