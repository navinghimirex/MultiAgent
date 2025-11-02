'use client';

import { useEffect, useReducer, useRef } from "react";
import type { ConnectionStatus, TranscriptEvent } from "@/lib/types";

type State = {
  status: ConnectionStatus;
  segments: TranscriptEvent[];
};

type Action =
  | { type: "status"; status: ConnectionStatus }
  | { type: "append"; segment: TranscriptEvent }
  | { type: "reset" };

const MAX_SEGMENTS = 100;

export const initialState: State = {
  status: "connecting",
  segments: [],
};

export function transcriptReducer(state: State, action: Action): State {
  if (action.type === "status") {
    return { ...state, status: action.status };
  }
  if (action.type === "append") {
    const segments = [...state.segments, action.segment].slice(-MAX_SEGMENTS);
    return { ...state, segments };
  }
  return initialState;
}

export function useTranscriptStream(endpoint: string = "/api/transcript") {
  const [state, dispatch] = useReducer(transcriptReducer, initialState);
  const retryRef = useRef<number | null>(null);

  useEffect(() => {
    let source: EventSource | null = null;
    let disposed = false;

    const connect = () => {
      dispatch({ type: "status", status: "connecting" });
      source = new EventSource(endpoint);
      source.onopen = () => {
        if (disposed) return;
        dispatch({ type: "status", status: "online" });
      };
      source.onmessage = (event) => {
        if (disposed) return;
        try {
          const data: TranscriptEvent = JSON.parse(event.data);
          dispatch({ type: "append", segment: data });
        } catch (error) {
          console.error("Failed to parse transcript event", error);
        }
      };
      source.onerror = () => {
        if (disposed) return;
        dispatch({ type: "status", status: "offline" });
        source?.close();
        if (retryRef.current) {
          window.clearTimeout(retryRef.current);
        }
        retryRef.current = window.setTimeout(connect, 1500);
      };
    };

    connect();
    return () => {
      disposed = true;
      source?.close();
      if (retryRef.current) {
        window.clearTimeout(retryRef.current);
      }
    };
  }, [endpoint]);

  return state;
}
