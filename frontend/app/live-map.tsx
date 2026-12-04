"use client";

import { CircleMarker, MapContainer, Polyline, Popup, TileLayer, ZoomControl, useMap } from "react-leaflet";
import type { LatLngExpression } from "leaflet";
import { Fragment, useEffect } from "react";
import { realmColors } from "./lib/realms";
import type { LivePosition } from "./types";
export type { LivePosition } from "./types";

type LiveMapProps = {
  positions: LivePosition[];
  selectedPersonId: string | null;
  followPerson: boolean;
  onSelect: (personId: string) => void;
};

function FollowPosition({ position, enabled }: { position: LivePosition | undefined; enabled: boolean }) {
  const map = useMap();

  useEffect(() => {
    if (!enabled || !position) return;
    map.flyTo([position.latitude, position.longitude], Math.max(map.getZoom(), 4), { animate: true, duration: 0.8 });
  }, [enabled, map, position?.latitude, position?.longitude]);

  return null;
}

export default function LiveMap({ positions, selectedPersonId, followPerson, onSelect }: LiveMapProps) {
  const selectedPosition = positions.find((position) => position.person_id === selectedPersonId);

  return (
    <MapContainer className="leaflet-live-map" center={[20, 0] as LatLngExpression} zoom={2} minZoom={2} maxZoom={13} worldCopyJump scrollWheelZoom={false} zoomControl={false}>
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        maxZoom={19}
      />
      <ZoomControl position="bottomright" />
      <FollowPosition position={selectedPosition} enabled={followPerson} />
      {positions.map((position) => {
        const selected = position.person_id === selectedPersonId;
        const color = realmColors[position.realm];
        const trail = position.trail.map((point) => [point.latitude, point.longitude] as [number, number]);
        return (
          <Fragment key={position.person_id}>
            {trail.length > 1 && <Polyline positions={trail} pathOptions={{ color, opacity: selected ? 0.8 : 0.28, weight: selected ? 3 : 1.5, dashArray: position.realm === "Earth" ? undefined : "5 7" }} />}
            <CircleMarker
              center={[position.latitude, position.longitude]}
              radius={selected ? 10 : 7}
              pathOptions={{
                color,
                fillColor: color,
                fillOpacity: selected ? 0.95 : 0.72,
                weight: selected ? 3 : 2,
                className: selected ? "marker-selected" : undefined,
              }}
              eventHandlers={{ click: () => onSelect(position.person_id) }}
            >
              <Popup>
                <div className="map-popup">
                  <div className="map-popup-head"><strong>{position.person_name}</strong><span>{position.call_sign}</span></div>
                  <p>{position.label}</p>
                  <small>{position.realm} · {position.body}</small>
                  <small>{position.status}</small>
                  <div className="map-popup-meta"><span>{position.speed_kmh.toLocaleString()} km/h</span><span>{Math.round(position.heading)}°</span></div>
                </div>
              </Popup>
            </CircleMarker>
          </Fragment>
        );
      })}
    </MapContainer>
  );
}
