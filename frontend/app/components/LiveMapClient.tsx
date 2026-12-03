"use client";

import dynamic from "next/dynamic";
import type { LivePosition } from "../types";

const LiveMap = dynamic<{
  positions: LivePosition[];
  selectedPersonId: string | null;
  followPerson: boolean;
  onSelect: (personId: string) => void;
}>(() => import("../live-map"), {
  ssr: false,
  loading: () => <div className="map-loading"><span className="pulse-dot" />Loading OpenStreetMap…</div>,
});

type LiveMapClientProps = {
  positions: LivePosition[];
  selectedPersonId: string | null;
  followPerson: boolean;
  onSelect: (personId: string) => void;
};

export default function LiveMapClient(props: LiveMapClientProps) {
  return <LiveMap {...props} />;
}
