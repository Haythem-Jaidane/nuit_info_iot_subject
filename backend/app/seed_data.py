from __future__ import annotations

import math
from datetime import datetime, timezone

from .models import (
    Person,
    PersonPosition,
    PersonTelemetry,
    TimelineEvent,
)

PEOPLE = [
    Person(id="amina-okafor", name="Amina Okafor", call_sign="AO-01", role="Orbital ecologist", origin="Lagos, Earth", accent="#ff9f68", status="Archive founder", bio="A systems biologist who made the first open-source ecological model for a self-repairing orbital habitat."),
    Person(id="leila-ben-youssef", name="Leïla Ben Youssef", call_sign="LB-14", role="Civic technologist", origin="Tunis, Earth", accent="#a88bff", status="Signal keeper", bio="She connected neighborhood-scale sensors into a public health commons that belonged to the people who used it."),
    Person(id="mateo-alvarez", name="Mateo Alvarez", call_sign="MA-18", role="Solar engineer", origin="Antofagasta, Earth", accent="#ffd166", status="Light architect", bio="An engineer who turned desert sunlight into a shared, continent-scale energy reserve."),
    Person(id="sora-kim", name="Sora Kim", call_sign="SK-24", role="Lunar archivist", origin="Busan, Earth", accent="#6ee7d8", status="Moonbound", bio="The archivist of the first intergenerational library placed in permanent shadow at the lunar south pole."),
    Person(id="noor-rahman", name="Noor Rahman", call_sign="NR-30", role="Climate cartographer", origin="Dhaka, Earth", accent="#7dc4ff", status="Tide listener", bio="A cartographer who made climate adaptation knowledge portable, local, and free to reuse."),
    Person(id="elias-mensah", name="Elias Mensah", call_sign="EM-36", role="Mars agronomist", origin="Accra, Earth", accent="#ff7f66", status="Red soil steward", bio="He found a microbial bridge between Earth soil and Martian regolith, making a garden possible beyond Earth."),
    Person(id="aya-petrov", name="Aya Petrov", call_sign="AP-42", role="Ocean-world physicist", origin="Vladivostok, Earth", accent="#75a7ff", status="Ice signal", bio="A physicist who listened for life-friendly chemistry beneath Europa's ice without disturbing it."),
    Person(id="tomas-ibarra", name="Tomás Ibarra", call_sign="TI-46", role="Lagrange mediator", origin="Quito, Earth", accent="#ffb65c", status="Bridge builder", bio="The mediator for a distributed civilization, keeping its knowledge commons human across Earth and deep space."),
]
PEOPLE_BY_ID = {person.id: person for person in PEOPLE}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


_position_rows = [
    ("amina-okafor", "Orbit", "Low Earth orbit", "Aurora Station uplink", 6.52, 3.38, "orbital relay · simulated ground track", 88, 27600),
    ("leila-ben-youssef", "Earth", "Earth", "Tunis Civic Lab", 36.8065, 10.1815, "moving · civic network", 94, 18),
    ("mateo-alvarez", "Earth", "Earth", "Atacama Light Exchange", -23.6509, -70.3975, "moving · solar field", 132, 6),
    ("sora-kim", "Moon", "Moon", "Shackleton Archive uplink", 35.1796, 129.0756, "lunar relay · simulated ground track", 212, 3680),
    ("noor-rahman", "Earth", "Earth", "Delta Listening Post", 23.8103, 90.4125, "moving · tide atlas", 42, 11),
    ("elias-mensah", "Mars", "Mars", "Nkrumah Habitat uplink", -4.6, 137.4, "Mars relay · simulated ground track", 301, 86),
    ("aya-petrov", "Deep space", "Europa", "Europa Listening Arc uplink", 64.1466, -21.9426, "deep-space relay · passive listen", 270, 0),
    ("tomas-ibarra", "Deep space", "Sun–Earth L4", "L4 Commons uplink", -0.1807, -78.4678, "L4 relay · governance channel", 15, 0),
]
POSITION_SEEDS = [
    PersonPosition(
        person_id=person_id,
        person_name=PEOPLE_BY_ID[person_id].name,
        call_sign=PEOPLE_BY_ID[person_id].call_sign,
        realm=realm,
        body=body,
        label=label,
        latitude=latitude,
        longitude=longitude,
        status=status,
        heading=heading,
        speed_kmh=speed,
        updated_at=_now(),
    )
    for person_id, realm, body, label, latitude, longitude, status, heading, speed in _position_rows
]


def egg_wave(phase: float, count: int = 96) -> list[float]:
    return [
        round(
            0.34 * math.sin(index * 0.18 + phase)
            + 0.12 * math.sin(index * 0.56 + phase * 1.7)
            + 0.06 * math.sin(index * 1.4 + phase * 0.4),
            4,
        )
        for index in range(count)
    ]


_telemetry_rows = [
    ("amina-okafor", 72, "FOCUSED", 68, 98.1, 94),
    ("leila-ben-youssef", 68, "CALM", 52, 98.4, 97),
    ("mateo-alvarez", 76, "DEEP FOCUS", 81, 97.8, 91),
    ("sora-kim", 64, "FOCUSED", 74, 98.8, 89),
    ("noor-rahman", 70, "CALM", 47, 98.2, 96),
    ("elias-mensah", 74, "MONITOR", 63, 97.5, 87),
    ("aya-petrov", 61, "DEEP FOCUS", 86, 98.6, 82),
    ("tomas-ibarra", 66, "CALM", 44, 98.0, 85),
]
TELEMETRY_SEEDS = [
    PersonTelemetry(
        person_id=person_id,
        person_name=PEOPLE_BY_ID[person_id].name,
        call_sign=PEOPLE_BY_ID[person_id].call_sign,
        heartbeat_bpm=heartbeat,
        brain_status=status,
        brain_load=brain_load,
        oxygen_pct=oxygen,
        signal_quality=signal,
        egg_trace=egg_wave(0.0),
        updated_at=_now(),
    )
    for person_id, heartbeat, status, brain_load, oxygen, signal in _telemetry_rows
]

# Compatibility fixture for tests; production runtime does not load or seed events.
EVENTS: list[TimelineEvent] = []
