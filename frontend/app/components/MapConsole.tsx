"use client";

import { Crosshair, MessageSquare } from "lucide-react";
import LiveMapClient from "./LiveMapClient";
import type { LivePosition } from "../types";

type MapConsoleProps = {
  positions: LivePosition[];
  selectedPosition: LivePosition | undefined;
  selectedPersonId: string | null;
  followPerson: boolean;
  onSelectPerson: (personId: string) => void;
  onToggleFollow: () => void;
  onOpenChat: (personId: string) => void;
};

export default function MapConsole({
  positions,
  selectedPosition,
  selectedPersonId,
  followPerson,
  onSelectPerson,
  onToggleFollow,
  onOpenChat,
}: MapConsoleProps) {
  const earthTracks = positions.filter((position) => position.realm === "Earth").length;

  return (
    <section className="panel map-panel" aria-label="Live position map">
      <div className="panel-head">
        <h2>Live map</h2>
        <span className="panel-note">{positions.length} tracks</span>
      </div>

      <div className="map-toolbar">
        <div className="track-readout">
          <span className="track-call">{selectedPosition?.call_sign ?? "–"}</span>
          <span className="track-person">{selectedPosition?.person_name ?? "No signal selected"}</span>
          <span className="track-place">
            {selectedPosition ? `${selectedPosition.realm} · ${selectedPosition.body} · ${selectedPosition.label}` : "Choose a track on the map"}
          </span>
        </div>
        <div className="map-actions">
          {selectedPosition && (
            <button
              type="button"
              className="btn btn-quiet btn-small"
              onClick={() => onOpenChat(selectedPosition.person_id)}
            >
              <MessageSquare size={15} />
              Ask {selectedPosition.call_sign}
            </button>
          )}
          <button
            type="button"
            className={`btn btn-small ${followPerson ? "btn-primary" : "btn-quiet"}`}
            onClick={onToggleFollow}
            disabled={!selectedPosition}
          >
            <Crosshair size={15} />
            {followPerson ? "Following" : "Follow"}
          </button>
        </div>
      </div>

      <div className="map-frame" data-ui>
        <LiveMapClient
          positions={positions}
          selectedPersonId={selectedPersonId}
          followPerson={followPerson}
          onSelect={onSelectPerson}
        />
      </div>

      <div className="map-foot">
        <span>{earthTracks} Earth tracks</span>
        <span>{positions.length - earthTracks} off-world relays</span>
        <span className="map-focus">Focus {selectedPosition?.label ?? "–"}</span>
      </div>
    </section>
  );
}
