from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

from .models import (
    Location,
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


def _event(
    event_id: str,
    year: int,
    date: str,
    person_id: str,
    title: str,
    achievement: str,
    summary: str,
    impact: str,
    location: dict[str, Any],
    category: str,
    tags: list[str],
) -> TimelineEvent:
    person = PEOPLE_BY_ID[person_id]
    return TimelineEvent(
        id=event_id,
        year=year,
        date=date,
        person_id=person_id,
        person_name=person.name,
        title=title,
        achievement=achievement,
        summary=summary,
        impact=impact,
        location=Location(**location),
        category=category,
        tags=tags,
        created_at=f"{date}T12:00:00+00:00",
    )


EVENTS = [
    _event("evt-2006-commons", 2006, "2006-03-18", "amina-okafor", "The first open climate commons", "Amina releases the living climate atlas", "A public model joins local observations from 38 cities and makes every assumption inspectable.", "Shared evidence becomes a civic resource instead of a private forecast.", {"label": "Lagos Sensor Garden", "realm": "Earth", "body": "Earth", "coordinates": "6.52° N, 3.38° E", "map_x": 53, "map_y": 56}, "Knowledge", ["open data", "climate", "commons"]),
    _event("evt-2010-water", 2010, "2010-09-04", "leila-ben-youssef", "Water remembers every neighborhood", "Leïla's low-cost water network goes live", "A community-built sensor mesh gives 12 million people an early warning before the next dry season.", "Infrastructure becomes legible to the people who maintain it.", {"label": "Medina Water Lab", "realm": "Earth", "body": "Earth", "coordinates": "36.81° N, 10.18° E", "map_x": 49, "map_y": 30}, "Care", ["water", "civic tech", "North Africa"]),
    _event("evt-2014-health", 2014, "2014-05-22", "leila-ben-youssef", "A health signal without a border", "The open health grid links clinics across the Mediterranean", "Clinics share anonymous patterns in real time and spot a preventable outbreak before it spreads.", "Care travels faster than the crisis it is designed to meet.", {"label": "Mediterranean Relay", "realm": "Earth", "body": "Earth", "coordinates": "35.00° N, 18.00° E", "map_x": 51, "map_y": 32}, "Care", ["health", "public good", "Mediterranean"]),
    _event("evt-2018-sun", 2018, "2018-11-02", "mateo-alvarez", "The desert starts sharing sunlight", "Mateo completes the Atacama light exchange", "A cooperative solar field routes surplus power to remote communities across three time zones.", "Energy abundance is measured by who can rely on it, not who owns the panels.", {"label": "Atacama Light Exchange", "realm": "Earth", "body": "Earth", "coordinates": "23.86° S, 69.13° W", "map_x": 30, "map_y": 71}, "Energy", ["solar", "cooperative", "Atacama"]),
    _event("evt-2022-seed", 2022, "2022-07-11", "amina-okafor", "A seed that can cross the dark", "The orbital habitat seed vault opens its doors", "Amina's rotating greenhouse grows 140 food plants with no soil and publishes every result back to Earth.", "A habitat becomes a teacher before it becomes a destination.", {"label": "Aurora Station", "realm": "Orbit", "body": "Low Earth orbit", "coordinates": "51.6° N orbital plane", "map_x": 68, "map_y": 25}, "Life support", ["orbit", "food", "ecology"]),
    _event("evt-2026-moon", 2026, "2026-02-16", "sora-kim", "A library in permanent shadow", "Sora archives humanity's first lunar commons", "A protected ice-cavern library stores languages, music, seeds, and the right for anyone to add a page.", "The first lunar landmark is a memory shared by everyone.", {"label": "Shackleton Archive", "realm": "Moon", "body": "Moon", "coordinates": "89.9° S, 0.0° E", "map_x": 77, "map_y": 38}, "Memory", ["Moon", "archive", "language"]),
    _event("evt-2030-tide", 2030, "2030-08-27", "noor-rahman", "The tide atlas becomes a public instrument", "Noor maps the first shared climate adaptation atlas", "Every coastal school can now rehearse a local flood plan with the same open planetary model.", "Preparation becomes a form of solidarity across generations.", {"label": "Delta Listening Post", "realm": "Earth", "body": "Earth", "coordinates": "23.81° N, 90.41° E", "map_x": 73, "map_y": 48}, "Resilience", ["climate", "deltas", "education"]),
    _event("evt-2033-lagrange", 2033, "2033-04-09", "tomas-ibarra", "A quiet bridge at L4", "Tomás opens the first interplanetary deliberation room", "People on Earth, the Moon, and the Mars fleet agree on a protocol for decisions that affect everyone.", "Distance changes the conversation, not the responsibility.", {"label": "L4 Commons", "realm": "Deep space", "body": "Sun–Earth L4", "coordinates": "1 AU, 60° ahead", "map_x": 87, "map_y": 19}, "Governance", ["Lagrange", "governance", "dialogue"]),
    _event("evt-2036-mars", 2036, "2036-12-01", "elias-mensah", "The first garden under a red sky", "Elias grows a cooperative Mars harvest", "A living soil consortium turns Martian regolith into a stable growing medium for the first shared harvest.", "The frontier is defined by care for a living system, not conquest of a place.", {"label": "Nkrumah Habitat", "realm": "Mars", "body": "Mars", "coordinates": "4.6° N, 137.4° E", "map_x": 83, "map_y": 67}, "Life support", ["Mars", "soil", "food"]),
    _event("evt-2038-aurora", 2038, "2038-06-18", "sora-kim", "The archive learns to listen", "The lunar library becomes a multilingual memory network", "Children on Earth can contribute oral history and hear it translated into every language in the archive.", "Preservation is no longer a vault; it is a conversation that keeps moving.", {"label": "Shackleton Archive", "realm": "Moon", "body": "Moon", "coordinates": "89.9° S, 0.0° E", "map_x": 77, "map_y": 38}, "Memory", ["Moon", "culture", "translation"]),
    _event("evt-2042-europa", 2042, "2042-10-30", "aya-petrov", "A signal beneath the ice", "Aya detects a living chemical rhythm at Europa", "A non-invasive probe hears a repeating chemistry that could only persist in a warm, active ocean.", "Humanity chooses to listen, document, and protect before it names what it found.", {"label": "Europa Listening Arc", "realm": "Deep space", "body": "Europa", "coordinates": "5.2 AU from Sun", "map_x": 92, "map_y": 50}, "Discovery", ["Europa", "science", "non-invasive"]),
    _event("evt-2044-repair", 2044, "2044-03-07", "mateo-alvarez", "The planetary repair treaty", "Mateo helps coordinate a global energy reset", "The light exchange evolves into a treaty that moves renewable power and repair skills to regions that need both.", "A planetary system becomes resilient when its knowledge is as distributed as its energy.", {"label": "Earth-Moon Energy Loop", "realm": "Orbit", "body": "Earth–Moon system", "coordinates": "384,400 km relay", "map_x": 61, "map_y": 78}, "Energy", ["energy", "treaty", "repair"]),
    _event("evt-2046-bridge", 2046, "2046-09-21", "tomas-ibarra", "The universe gets a shared address book", "Tomás launches the humanity continuity protocol", "A public protocol lets every habitat record who they are, what they learned, and what they promise to protect.", "The milestone is not expansion; it is remembering that every future is connected.", {"label": "L4 Commons", "realm": "Deep space", "body": "Sun–Earth L4", "coordinates": "1 AU, 60° ahead", "map_x": 87, "map_y": 19}, "Governance", ["future", "protocol", "continuity"]),
]
