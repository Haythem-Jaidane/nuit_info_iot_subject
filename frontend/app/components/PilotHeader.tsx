"use client";

import { useEffect, useState } from "react";
import type { ConnectionState } from "../types";

type PilotHeaderProps = {
  connection: ConnectionState;
  selectedCount?: number;
  mode?: "intro" | "console";
  onOpenSetup?: () => void;
  isEndingSession?: boolean;
};

const STATUS: Record<ConnectionState, string> = {
  live: "Link stable",
  demo: "Demo feed",
  offline: "Link lost",
  connecting: "Connecting",
};

export default function PilotHeader({ connection, selectedCount, mode = "intro", onOpenSetup, isEndingSession = false }: PilotHeaderProps) {
  const [utcTime, setUtcTime] = useState("--:--:--");

  useEffect(() => {
    const updateTime = () => setUtcTime(new Date().toISOString().slice(11, 19));
    updateTime();
    const timer = setInterval(updateTime, 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Universe Digital Twin home">
          <span className="brand-mark" aria-hidden="true" />
          <span className="brand-name">Universe Digital Twin</span>
        </a>

        {mode === "intro" && (
          <nav className="topnav" aria-label="Page sections">
            <a href="#ledger">Ledger</a>
            <a href="#realms">Realms</a>
            <a href="#subjects">Subjects</a>
          </nav>
        )}

        <div className="topmeta">
          <span className="status">
            <span className="status-dot" data-state={connection} aria-hidden="true" />
            {STATUS[connection]}
          </span>
          <span className="topmeta-time">{utcTime} UTC</span>
          {mode === "console" && onOpenSetup && (
            <button type="button" className="topmeta-action" onClick={onOpenSetup} disabled={isEndingSession}>
              {isEndingSession ? "Ending session…" : `End simulation${typeof selectedCount === "number" ? ` (${selectedCount})` : ""}`}
            </button>
          )}
        </div>
      </header>
    </div>
  );
}
