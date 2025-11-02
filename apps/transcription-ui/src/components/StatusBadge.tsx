'use client';

import clsx from "clsx";
import type { ConnectionStatus } from "@/lib/types";

type Props = {
  status: ConnectionStatus;
};

const STATUS_COPY: Record<ConnectionStatus, string> = {
  connecting: "Connecting…",
  online: "Live",
  offline: "Offline",
};

export function StatusBadge({ status }: Props) {
  return (
    <span
      className={clsx(
        "inline-flex items-center gap-2 rounded-full border px-4 py-2 text-sm font-medium",
        status === "online" && "border-emerald-500/40 bg-emerald-500/10 text-emerald-300",
        status === "connecting" && "border-yellow-400/50 bg-yellow-300/10 text-yellow-200",
        status === "offline" && "border-rose-500/40 bg-rose-500/10 text-rose-300",
      )}
    >
      <span
        className={clsx(
          "h-2.5 w-2.5 rounded-full",
          status === "online" && "bg-emerald-400 animate-pulse",
          status === "connecting" && "bg-yellow-300 animate-pulse",
          status === "offline" && "bg-rose-400",
        )}
      />
      {STATUS_COPY[status]}
    </span>
  );
}
