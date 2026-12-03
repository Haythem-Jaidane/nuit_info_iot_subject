import type { LivePosition, PersonProfile, PersonTelemetry, Realm, TimelineEvent } from "../types";

export const demoPeople: PersonProfile[] = [
  { id: "amina-okafor", name: "Amina Okafor", call_sign: "AO-01", role: "Orbital ecologist", origin: "Lagos, Earth", accent: "#ff9f68", status: "Archive founder", bio: "A systems biologist who made the first open-source ecological model for a self-repairing orbital habitat." },
  { id: "leila-ben-youssef", name: "Leïla Ben Youssef", call_sign: "LB-14", role: "Civic technologist", origin: "Tunis, Earth", accent: "#a88bff", status: "Signal keeper", bio: "She connected neighborhood-scale sensors into a public health commons that belonged to the people who used it." },
  { id: "mateo-alvarez", name: "Mateo Alvarez", call_sign: "MA-18", role: "Solar engineer", origin: "Antofagasta, Earth", accent: "#ffd166", status: "Light architect", bio: "An engineer who turned desert sunlight into a shared, continent-scale energy reserve." },
  { id: "sora-kim", name: "Sora Kim", call_sign: "SK-24", role: "Lunar archivist", origin: "Busan, Earth", accent: "#6ee7d8", status: "Moonbound", bio: "The archivist of the first intergenerational library placed in permanent shadow at the lunar south pole." },
  { id: "noor-rahman", name: "Noor Rahman", call_sign: "NR-30", role: "Climate cartographer", origin: "Dhaka, Earth", accent: "#7dc4ff", status: "Tide listener", bio: "A cartographer who made climate adaptation knowledge portable, local, and free to reuse." },
  { id: "elias-mensah", name: "Elias Mensah", call_sign: "EM-36", role: "Mars agronomist", origin: "Accra, Earth", accent: "#ff7f66", status: "Red soil steward", bio: "He found a microbial bridge between Earth soil and Martian regolith, making a garden possible beyond Earth." },
  { id: "aya-petrov", name: "Aya Petrov", call_sign: "AP-42", role: "Ocean-world physicist", origin: "Vladivostok, Earth", accent: "#75a7ff", status: "Ice signal", bio: "A physicist who listened for life-friendly chemistry beneath Europa's ice without disturbing it." },
  { id: "tomas-ibarra", name: "Tomás Ibarra", call_sign: "TI-46", role: "Lagrange mediator", origin: "Quito, Earth", accent: "#ffb65c", status: "Bridge builder", bio: "The mediator for a distributed civilization, keeping its knowledge commons human across Earth and deep space." },
];

const makePosition = (
  person_id: string,
  person_name: string,
  call_sign: string,
  realm: Realm,
  body: string,
  label: string,
  latitude: number,
  longitude: number,
  status: string,
  heading: number,
  speed_kmh: number,
): LivePosition => ({
  person_id,
  person_name,
  call_sign,
  realm,
  body,
  label,
  latitude,
  longitude,
  status,
  heading,
  speed_kmh,
  updated_at: "2026-12-03T00:00:00+00:00",
  trail: [],
});

export const demoPositions: LivePosition[] = [
  makePosition("amina-okafor", "Amina Okafor", "AO-01", "Orbit", "Low Earth orbit", "Aurora Station uplink", 6.52, 3.38, "orbital relay · simulated ground track", 88, 27600),
  makePosition("leila-ben-youssef", "Leïla Ben Youssef", "LB-14", "Earth", "Earth", "Tunis Civic Lab", 36.8065, 10.1815, "moving · civic network", 94, 18),
  makePosition("mateo-alvarez", "Mateo Alvarez", "MA-18", "Earth", "Earth", "Atacama Light Exchange", -23.6509, -70.3975, "moving · solar field", 132, 6),
  makePosition("sora-kim", "Sora Kim", "SK-24", "Moon", "Moon", "Shackleton Archive uplink", 35.1796, 129.0756, "lunar relay · simulated ground track", 212, 3680),
  makePosition("noor-rahman", "Noor Rahman", "NR-30", "Earth", "Earth", "Delta Listening Post", 23.8103, 90.4125, "moving · tide atlas", 42, 11),
  makePosition("elias-mensah", "Elias Mensah", "EM-36", "Mars", "Mars", "Nkrumah Habitat uplink", -4.6, 137.4, "Mars relay · simulated ground track", 301, 86),
  makePosition("aya-petrov", "Aya Petrov", "AP-42", "Deep space", "Europa", "Europa Listening Arc uplink", 64.1466, -21.9426, "deep-space relay · passive listen", 270, 0),
  makePosition("tomas-ibarra", "Tomás Ibarra", "TI-46", "Deep space", "Sun–Earth L4", "L4 Commons uplink", -0.1807, -78.4678, "L4 relay · governance channel", 15, 0),
];

type EventSeed = Omit<TimelineEvent, "person_name" | "title" | "summary" | "impact" | "location" | "source" | "created_at"> & {
  title: string;
  summary: string;
  impact: string;
  location: { label: string; realm: Realm; body: string; coordinates: string; map_x: number; map_y: number };
};

const eventSeed = (seed: EventSeed): TimelineEvent => ({
  ...seed,
  person_name: demoPositions.find((person) => person.person_id === seed.person_id)?.person_name ?? seed.person_id,
  source: "fictional-ledger",
  created_at: `${seed.date}T12:00:00+00:00`,
});

export const demoEvents: TimelineEvent[] = [
  eventSeed({ id: "evt-2006-commons", year: 2006, date: "2006-03-18", person_id: "amina-okafor", title: "The first open climate commons", achievement: "Amina releases the living climate atlas", summary: "A public model joins local observations from 38 cities.", impact: "Shared evidence becomes a civic resource.", location: { label: "Lagos Sensor Garden", realm: "Earth", body: "Earth", coordinates: "6.52° N, 3.38° E", map_x: 53, map_y: 56 }, category: "Knowledge", tags: ["open data", "climate"] }),
  eventSeed({ id: "evt-2010-water", year: 2010, date: "2010-09-04", person_id: "leila-ben-youssef", title: "Water remembers every neighborhood", achievement: "Leïla's low-cost water network goes live", summary: "A community-built sensor mesh gives early warning before the next dry season.", impact: "Infrastructure becomes legible to the people who maintain it.", location: { label: "Medina Water Lab", realm: "Earth", body: "Earth", coordinates: "36.81° N, 10.18° E", map_x: 49, map_y: 30 }, category: "Care", tags: ["water", "civic tech"] }),
  eventSeed({ id: "evt-2018-sun", year: 2018, date: "2018-11-02", person_id: "mateo-alvarez", title: "The desert starts sharing sunlight", achievement: "Mateo completes the Atacama light exchange", summary: "A cooperative solar field routes surplus power to remote communities.", impact: "Energy abundance is measured by who can rely on it.", location: { label: "Atacama Light Exchange", realm: "Earth", body: "Earth", coordinates: "23.86° S, 69.13° W", map_x: 30, map_y: 71 }, category: "Energy", tags: ["solar", "cooperative"] }),
  eventSeed({ id: "evt-2022-seed", year: 2022, date: "2022-07-11", person_id: "amina-okafor", title: "A seed that can cross the dark", achievement: "The orbital habitat seed vault opens its doors", summary: "A rotating greenhouse grows 140 food plants with no soil.", impact: "A habitat becomes a teacher before it becomes a destination.", location: { label: "Aurora Station", realm: "Orbit", body: "Low Earth orbit", coordinates: "51.6° N orbital plane", map_x: 68, map_y: 25 }, category: "Life support", tags: ["orbit", "food"] }),
  eventSeed({ id: "evt-2026-moon", year: 2026, date: "2026-02-16", person_id: "sora-kim", title: "A library in permanent shadow", achievement: "Sora archives humanity's first lunar commons", summary: "A protected ice-cavern library stores languages, music, and seeds.", impact: "The first lunar landmark is a memory shared by everyone.", location: { label: "Shackleton Archive", realm: "Moon", body: "Moon", coordinates: "89.9° S, 0.0° E", map_x: 77, map_y: 38 }, category: "Memory", tags: ["Moon", "archive"] }),
  eventSeed({ id: "evt-2030-tide", year: 2030, date: "2030-08-27", person_id: "noor-rahman", title: "The tide atlas becomes a public instrument", achievement: "Noor maps the first shared climate adaptation atlas", summary: "Every coastal school can rehearse a local flood plan.", impact: "Preparation becomes a form of solidarity across generations.", location: { label: "Delta Listening Post", realm: "Earth", body: "Earth", coordinates: "23.81° N, 90.41° E", map_x: 73, map_y: 48 }, category: "Resilience", tags: ["climate", "deltas"] }),
  eventSeed({ id: "evt-2036-mars", year: 2036, date: "2036-12-01", person_id: "elias-mensah", title: "The first garden under a red sky", achievement: "Elias grows a cooperative Mars harvest", summary: "A living soil consortium turns Martian regolith into a stable growing medium.", impact: "The frontier is defined by care for a living system.", location: { label: "Nkrumah Habitat", realm: "Mars", body: "Mars", coordinates: "4.6° N, 137.4° E", map_x: 83, map_y: 67 }, category: "Life support", tags: ["Mars", "soil"] }),
  eventSeed({ id: "evt-2042-europa", year: 2042, date: "2042-10-30", person_id: "aya-petrov", title: "A signal beneath the ice", achievement: "Aya detects a living chemical rhythm at Europa", summary: "A non-invasive probe hears a repeating chemistry beneath the ice.", impact: "Humanity chooses to listen and protect before it names what it found.", location: { label: "Europa Listening Arc", realm: "Deep space", body: "Europa", coordinates: "5.2 AU from Sun", map_x: 92, map_y: 50 }, category: "Discovery", tags: ["Europa", "science"] }),
  eventSeed({ id: "evt-2046-bridge", year: 2046, date: "2046-09-21", person_id: "tomas-ibarra", title: "The universe gets a shared address book", achievement: "Tomás launches the humanity continuity protocol", summary: "Every habitat can record who they are and what they promise to protect.", impact: "The milestone is remembering that every future is connected.", location: { label: "L4 Commons", realm: "Deep space", body: "Sun–Earth L4", coordinates: "1 AU, 60° ahead", map_x: 87, map_y: 19 }, category: "Governance", tags: ["future", "protocol"] }),
];

const eggWave = (phase: number, count = 96) => Array.from({ length: count }, (_, index) => Number((0.34 * Math.sin(index * 0.18 + phase) + 0.12 * Math.sin(index * 0.56 + phase * 1.7) + 0.06 * Math.sin(index * 1.4 + phase * 0.4)).toFixed(4)));

export const demoTelemetry: PersonTelemetry[] = demoPositions.map((position, index) => ({
  person_id: position.person_id,
  person_name: position.person_name,
  call_sign: position.call_sign,
  heartbeat_bpm: 68 + (index % 4) * 2,
  brain_status: ["FOCUSED", "CALM", "DEEP FOCUS", "MONITOR"][index % 4],
  brain_load: 48 + (index * 7) % 42,
  oxygen_pct: 97.8 + (index % 4) * 0.2,
  signal_quality: 82 + (index * 3) % 17,
  egg_trace: eggWave(index * 0.7),
  updated_at: "2026-12-03T00:00:00+00:00",
}));
