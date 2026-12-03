"use client";

import { Pause, Play, SkipBack } from "lucide-react";
import { eventMonthIndex, formatTimelineMonth, TIMELINE_START_YEAR, TIMELINE_LAST_INDEX } from "../lib/pilot-utils";
import type { TimelineEvent } from "../types";

type TimelinePanelProps = {
  events: TimelineEvent[];
  monthIndex: number;
  isPlaying: boolean;
  activePersonName?: string;
  selectedEventId: string | null;
  onScrub: (monthIndex: number) => void;
  onTogglePlayback: () => void;
  onSelectEvent: (event: TimelineEvent) => void;
};

const YEAR_TICKS = [2006, 2016, 2026, 2036, 2046];

export default function TimelinePanel({
  events,
  monthIndex,
  isPlaying,
  activePersonName,
  selectedEventId,
  onScrub,
  onTogglePlayback,
  onSelectEvent,
}: TimelinePanelProps) {
  const dateLabel = formatTimelineMonth(monthIndex);
  const currentEvents = events.filter((event) => eventMonthIndex(event) <= monthIndex).length;

  return (
    <section className="timeline" aria-label="Humanity timeline playback">
      <div className="timeline-head">
        <div className="timeline-date">
          <span className="timeline-label">Simulation month</span>
          <strong className="timeline-value" key={dateLabel}>{dateLabel}</strong>
          <div className="timeline-readout">
            <span>{currentEvents} of {events.length} milestones</span>
            <span>{isPlaying ? "Playing · one month per second" : "Paused"}</span>
            {activePersonName && <span>Following {activePersonName}</span>}
          </div>
        </div>
        <div className="timeline-controls">
          <button
            type="button"
            className="btn btn-quiet btn-square"
            onClick={() => onScrub(0)}
            aria-label="Return to January 2006"
            title="Return to January 2006"
          >
            <SkipBack size={18} />
          </button>
          <button type="button" className="btn btn-primary" onClick={onTogglePlayback}>
            {isPlaying ? <Pause size={17} /> : <Play size={17} />}
            {isPlaying ? "Pause" : "Play"}
          </button>
        </div>
      </div>

      <div className="timeline-track">
        <div className="timeline-rail" aria-hidden="true">
          <span className="timeline-progress" style={{ width: `${(monthIndex / TIMELINE_LAST_INDEX) * 100}%` }} />
        </div>

        {YEAR_TICKS.map((year, index) => {
          const tickIndex = (year - TIMELINE_START_YEAR) * 12;
          const tickClass =
            index === 0 ? "timeline-tick is-first" : index === YEAR_TICKS.length - 1 ? "timeline-tick is-last" : "timeline-tick";
          return (
            <div className={tickClass} key={year} style={{ left: `${(tickIndex / TIMELINE_LAST_INDEX) * 100}%` }} aria-hidden="true">
              <span>{year}</span>
            </div>
          );
        })}

        {events.map((event) => {
          const eventIndex = eventMonthIndex(event);
          const isFuture = eventIndex > monthIndex;
          const isSelected = selectedEventId === event.id;
          return (
            <button
              key={event.id}
              type="button"
              className={`timeline-marker ${isFuture ? "is-future" : ""} ${isSelected ? "is-selected" : ""}`}
              style={{ left: `${(eventIndex / TIMELINE_LAST_INDEX) * 100}%`, top: "41px" }}
              title={`${event.date} · ${event.achievement}`}
              aria-label={`Go to ${event.date}: ${event.achievement}`}
              onClick={() => onSelectEvent(event)}
            />
          );
        })}

        <input
          className="timeline-scrubber"
          type="range"
          min={0}
          max={TIMELINE_LAST_INDEX}
          value={monthIndex}
          aria-label="Scrub timeline by month"
          onChange={(event) => onScrub(Number(event.target.value))}
        />
      </div>

      <div className="timeline-ends">
        <span>January 2006</span>
        <span>December 2046</span>
      </div>
    </section>
  );
}
