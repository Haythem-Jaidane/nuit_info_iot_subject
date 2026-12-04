export type Realm = "Earth" | "Orbit" | "Moon" | "Mars" | "Deep space";

export type PersonProfile = {
  id: string;
  name: string;
  call_sign: string;
  role: string;
  origin: string;
  accent: string;
  status: string;
  bio: string;
};

export type PersonCreatePayload = Omit<PersonProfile, "id"> & { id?: string };

export type PositionPoint = {
  latitude: number;
  longitude: number;
  recorded_at: string;
};

export type LivePosition = {
  person_id: string;
  person_name: string;
  call_sign: string;
  realm: Realm;
  body: string;
  label: string;
  latitude: number;
  longitude: number;
  status: string;
  heading: number;
  speed_kmh: number;
  updated_at: string;
  trail: PositionPoint[];
};

export type TimelineEvent = {
  id: string;
  year: number;
  date: string;
  person_id: string;
  person_name: string;
  title: string;
  achievement: string;
  summary: string;
  impact: string;
  location: {
    label: string;
    realm: Realm;
    body: string;
    coordinates: string;
    map_x: number;
    map_y: number;
  };
  category: string;
  tags: string[];
  source: string;
  created_at: string;
};

export type PersonTelemetry = {
  person_id: string;
  person_name: string;
  call_sign: string;
  heartbeat_bpm: number;
  brain_status: string;
  brain_load: number;
  oxygen_pct: number;
  signal_quality: number;
  egg_trace: number[];
  updated_at: string;
};

export type ConnectionState = "connecting" | "live" | "demo" | "offline";

export type ChatRole = "user" | "assistant";

export type ChatMessage = {
  id: string;
  role: ChatRole;
  content: string;
  createdAt: string;
  model?: string;
  sources?: string[];
};

export type ChatApiResponse = {
  answer: string;
  model: string;
  sources: string[];
};

export type StreamMessage =
  | {
      type: "snapshot";
      events?: TimelineEvent[];
      positions?: LivePosition[];
      telemetry?: PersonTelemetry[];
    }
  | { type: "timeline_event"; event: TimelineEvent }
  | { type: "person_position"; position: LivePosition }
  | { type: "person_telemetry"; telemetry: PersonTelemetry };
