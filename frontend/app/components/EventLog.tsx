"use client";

import type { TimelineEvent } from "../types";

type EventLogProps = {
  events: TimelineEvent[];
  connectionIsLive: boolean;
  selectedEventId: string | null;
  onSelectEvent: (event: TimelineEvent) => void;
};

export default function EventLog({ events, connectionIsLive, selectedEventId, onSelectEvent }: EventLogProps) {
  return (
    <section className="panel event-panel" aria-label="Milestone event log">
      <div className="panel-head">
        <h2>Event log</h2>
        <span className="panel-note">{connectionIsLive ? "Streaming" : "Archive"}</span>
      </div>

      <div className="event-list" role="region" aria-label="Milestones through the current month" tabIndex={0}>
        {events.length === 0 ? (
          <p className="event-empty">No milestone has happened yet at this simulation month. Keep the timeline running.</p>
        ) : (
          events.map((event) => (
            <button
              type="button"
              className={`event-row ${selectedEventId === event.id ? "is-selected" : ""}`}
              key={event.id}
              onClick={() => onSelectEvent(event)}
            >
              <span className="event-year">{event.year}</span>
              <span className="event-body">
                <span className="event-achievement">{event.achievement}</span>
                <span className="event-meta">
                  {event.person_name} · {event.location.label} · {event.category}
                </span>
              </span>
            </button>
          ))
        )}
      </div>
    </section>
  );
}
