import type { LivePosition, PersonProfile, PersonTelemetry, Realm } from "../types";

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
