"use client";

import { MessageSquare } from "lucide-react";
import { formatTime, tracePath } from "../lib/pilot-utils";
import type { PersonTelemetry } from "../types";

type TelemetryRailProps = {
  telemetry: PersonTelemetry | undefined;
  onOpenChat?: () => void;
};

export default function TelemetryRail({ telemetry, onOpenChat }: TelemetryRailProps) {
  const amplitude = telemetry?.egg_trace.length ? Math.max(...telemetry.egg_trace).toFixed(2) : "–";

  return (
    <aside className="telemetry" aria-label="Selected person telemetry">
      <div className="telemetry-head">
        <div>
          <h2>{telemetry?.person_name ?? "Awaiting signal"}</h2>
          <p>{telemetry ? `${telemetry.call_sign} · selected signal` : "No subject selected"}</p>
        </div>
        {onOpenChat && (
          <button type="button" className="icon-btn" onClick={onOpenChat} title="Open subject chat" aria-label="Open subject chat">
            <MessageSquare size={16} />
          </button>
        )}
      </div>

      <section className="vital" aria-label="Heartbeat">
        <div className="vital-head">
          <span>Heartbeat</span>
          <span className="live-tag">Live</span>
        </div>
        <div className="vital-number">
          {telemetry?.heartbeat_bpm ?? "–"}
          <span>BPM</span>
        </div>
        <div className="meter">
          <span style={{ width: `${Math.min(100, ((telemetry?.heartbeat_bpm ?? 0) / 120) * 100)}%` }} />
        </div>
        <div className="vital-meta">
          <span>O2 <b>{telemetry ? `${telemetry.oxygen_pct.toFixed(1)}%` : "–"}</b></span>
          <span>Signal <b>{telemetry ? `${telemetry.signal_quality}%` : "–"}</b></span>
        </div>
      </section>

      <section className="vital" aria-label="Neural load">
        <div className="vital-head">
          <span>Neural load</span>
          <span className="live-tag">{telemetry?.brain_status ?? "No data"}</span>
        </div>
        <div className="vital-number">
          {telemetry ? telemetry.brain_load : "–"}
          <span>%</span>
        </div>
        <div className="meter">
          <span style={{ width: `${telemetry?.brain_load ?? 0}%` }} />
        </div>
        <div className="vital-meta">
          <span>Cognitive <b>{telemetry?.brain_status?.toLowerCase() ?? "–"}</b></span>
          <span>Channel <b>EGG-01</b></span>
        </div>
      </section>

      <section className="vital" aria-label="Neural trace">
        <div className="vital-head">
          <span>Neural trace</span>
          <span className="live-tag">96 samples</span>
        </div>
        <div className="vital-meta">
          <span>{telemetry?.call_sign ?? "–"} · neural channel</span>
          <span>{telemetry ? formatTime(telemetry.updated_at) : "–"}</span>
        </div>
        <div className="trace">
          <svg viewBox="0 0 100 60" preserveAspectRatio="none" role="img" aria-label="Electroencephalogram trace">
            <path d="M0 30 H100" className="trace-baseline" />
            <polyline points={tracePath(telemetry?.egg_trace ?? [])} className="egg-line" />
          </svg>
        </div>
        <div className="trace-caption">
          <span>Amplitude <b>{amplitude}</b></span>
          <span>Channel EGG-01</span>
        </div>
      </section>
    </aside>
  );
}
