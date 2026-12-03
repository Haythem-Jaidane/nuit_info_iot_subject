"use client";

import { ArrowRight, Check, MessageSquare } from "lucide-react";
import type { CSSProperties } from "react";
import { realmColors } from "../lib/realms";
import type { LivePosition, PersonProfile, PersonTelemetry, TimelineEvent } from "../types";

type IntroConsoleProps = {
  people: PersonProfile[];
  positions: LivePosition[];
  telemetry: PersonTelemetry[];
  events: TimelineEvent[];
  selectedIds: string[];
  onTogglePerson: (personId: string) => void;
  onSelectGroup: (personIds: string[]) => void;
  onChatWithPerson: (personId: string) => void;
  onLaunch: () => void;
  onLaunchAtEvent: (event: TimelineEvent) => void;
};

const REVEAL = (index: number, step = 45): CSSProperties =>
  ({ "--reveal-delay": `${index * step}ms` }) as CSSProperties;

const REALMS = [
  {
    name: "Earth",
    note: "City lights, DMSP",
    src: "/assets/earth-s-city-lights-by-dmsp-1994.jpg",
    alt: "Earth at night, its continents traced by city lights",
  },
  {
    name: "Orbit",
    note: "ISS, STS-135",
    src: "/assets/sts-135-final-flyaround-of-iss-1.jpg",
    alt: "The International Space Station above the curved Earth",
  },
  {
    name: "Moon",
    note: "Surveyor 3",
    src: "/assets/surface-of-the-moon-as-seen-by.jpg",
    alt: "The grey, cratered surface of the Moon",
  },
  {
    name: "Mars",
    note: "Korolev crater",
    src: "/assets/perspective-view-of-korolev-crater.jpg",
    alt: "A wide ice-filled crater on Mars",
  },
  {
    name: "Deep space",
    note: "Europa mosaic",
    src: "/assets/pia19048-realistic-color-europa-mosaic-original.jpg",
    alt: "The cracked icy surface of Europa",
  },
];

export default function IntroConsole({
  people,
  positions,
  telemetry,
  events,
  selectedIds,
  onTogglePerson,
  onSelectGroup,
  onChatWithPerson,
  onLaunch,
  onLaunchAtEvent,
}: IntroConsoleProps) {
  const positionById = new Map(positions.map((item) => [item.person_id, item]));
  const telemetryById = new Map(telemetry.map((item) => [item.person_id, item]));
  const selectedSet = new Set(selectedIds);

  const earthIds = people
    .filter((person) => positionById.get(person.id)?.realm === "Earth")
    .map((person) => person.id);
  const offWorldIds = people
    .filter((person) => {
      const realm = positionById.get(person.id)?.realm;
      return realm && realm !== "Earth";
    })
    .map((person) => person.id);

  return (
    <div>
      <section className="hero shell" aria-labelledby="hero-title">
        <h1 className="hero-title" id="hero-title" data-reveal>
          <span>Humanity,</span>
          <span>2006 to 2046.</span>
        </h1>

        <div className="hero-body">
          <div className="hero-copy" data-reveal style={REVEAL(1)}>
            <p className="hero-lead">
              A fictional observatory for eight people moving between Earth, orbit, the Moon, Mars and deep space. Read
              the decisions that carried them outward, then replay forty years of milestones month by month.
            </p>
            <div className="hero-actions">
              <button type="button" className="btn btn-primary" onClick={onLaunch} disabled={selectedIds.length === 0}>
                Launch simulation
                <ArrowRight size={17} />
              </button>
              <a className="btn btn-ghost" href="#ledger">
                Read the ledger
              </a>
            </div>
            <div className="hero-stats">
              <span><b>{selectedIds.length} of {people.length}</b> subjects</span>
              <span><b>5</b> realms</span>
              <span><b>40</b> years</span>
            </div>
          </div>

          <figure className="hero-media" data-reveal style={REVEAL(2)}>
            <div className="hero-media-frame">
              <img
                src="/assets/earth-s-city-lights-by-dmsp-1994.jpg"
                alt="Earth at night, its continents traced by the lights of cities"
                width={1920}
                height={960}
              />
            </div>
          </figure>
        </div>
      </section>

      <section className="ledger shell" id="ledger" aria-labelledby="ledger-title">
        <div className="section-head" data-reveal>
          <h2 id="ledger-title">Forty years, nine decisions.</h2>
          <p>
            Each entry opens the console at the month it happened. The record is fictional; the science underneath it is
            not.
          </p>
        </div>

        <ul className="ledger-list">
          {events.map((event, index) => {
            const color = realmColors[event.location.realm];
            return (
              <li key={event.id} data-reveal style={REVEAL(index, 35)}>
                <button type="button" className="ledger-row" onClick={() => onLaunchAtEvent(event)}>
                  <span className="ledger-year">{event.year}</span>
                  <span className="ledger-main">
                    <strong>{event.achievement}</strong>
                    <span>{event.summary}</span>
                  </span>
                  <span className="ledger-meta">
                    <span className="subject-realm">
                      <i style={{ background: color }} />
                      {event.location.realm}
                    </span>
                    <span>{event.person_name}</span>
                    <span>{event.location.label}</span>
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      </section>

      <section className="realms shell" aria-labelledby="realms-title">
        <div className="section-head" data-reveal>
          <h2 id="realms-title">One species, five addresses.</h2>
          <p>
            The twin treats each environment as a place with its own rules, not a backdrop. Earth is still home; the
            rest are places we are learning to keep.
          </p>
        </div>

        <div className="realms-grid">
          <figure className="realm" data-reveal style={REVEAL(0)}>
            <video
              autoPlay
              muted
              loop
              playsInline
              poster="/assets/dscovr-epic-earth-rotation-poster.jpg"
              aria-label="Earth rotating, seen by the DSCOVR EPIC camera"
            >
              <source src="/assets/dscovr-epic-earth-rotation.webm" type="video/webm" />
            </video>
            <figcaption>
              <strong>Earth</strong>
              <span>DSCOVR / EPIC</span>
            </figcaption>
          </figure>
          {REALMS.slice(1).map((realm, index) => (
            <figure className="realm" key={realm.name} data-reveal style={REVEAL(index + 1)}>
              <img src={realm.src} alt={realm.alt} width={1920} height={1080} loading="lazy" />
              <figcaption>
                <strong>{realm.name}</strong>
                <span>{realm.note}</span>
              </figcaption>
            </figure>
          ))}
        </div>
      </section>

      <section className="subjects shell" aria-labelledby="subjects-title">
        <div className="subjects-head" data-reveal>
          <div>
            <h2 id="subjects-title">Eight people, one shared record.</h2>
            <p>
              Choose who enters the simulation. Their positions, vitals and conversations stay in the console; the
              ledger stays open to everyone.
            </p>
          </div>
          <div className="subject-filters" role="group" aria-label="Quick subject selection">
            <button type="button" className="filter-btn" onClick={() => onSelectGroup(people.map((person) => person.id))}>
              All
            </button>
            <button type="button" className="filter-btn" onClick={() => onSelectGroup(earthIds)}>
              Earth
            </button>
            <button type="button" className="filter-btn" onClick={() => onSelectGroup(offWorldIds)}>
              Off-world
            </button>
            <button type="button" className="filter-btn" onClick={() => onSelectGroup([])}>
              Clear
            </button>
          </div>
        </div>

        <div className="subject-summary" data-reveal>
          <span>
            <strong>{selectedIds.length}</strong> of {people.length} subjects selected
          </span>
          <span>Select a row to include or remove a subject.</span>
        </div>

        <ul className="subject-list">
          {people.map((person, index) => {
            const isSelected = selectedSet.has(person.id);
            const position = positionById.get(person.id);
            const vitals = telemetryById.get(person.id);
            const realm = position?.realm ?? "Earth";

            return (
              <li key={person.id} data-reveal style={REVEAL(index, 30)}>
                <div
                  role="button"
                  tabIndex={0}
                  className={`subject-row ${isSelected ? "is-selected" : ""}`}
                  onClick={() => onTogglePerson(person.id)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter" || event.key === " ") {
                      event.preventDefault();
                      onTogglePerson(person.id);
                    }
                  }}
                  aria-pressed={isSelected}
                >
                  <span className="subject-check" aria-hidden="true">
                    {isSelected && <Check size={16} strokeWidth={2.5} />}
                  </span>
                  <div className="subject-identity">
                    <span className="subject-name">{person.name}</span>
                    <span className="subject-role">{person.role} · {person.status}</span>
                    <p className="subject-bio">{person.bio}</p>
                  </div>
                  <div className="subject-place">
                    <span className="subject-realm">
                      <i style={{ background: realmColors[realm] }} />
                      {realm}
                    </span>
                    <span className="subject-location">{position?.label ?? person.origin}</span>
                    <span className="subject-signal">
                      <b>{vitals ? `${vitals.heartbeat_bpm} BPM` : "No signal"}</b>
                      <span>{vitals?.brain_status ?? "Archive only"}</span>
                    </span>
                    {isSelected && (
                      <button
                        type="button"
                        className="subject-chat"
                        onClick={(event) => {
                          event.stopPropagation();
                          onChatWithPerson(person.id);
                        }}
                      >
                        <MessageSquare size={14} />
                        Ask {person.call_sign}
                      </button>
                    )}
                  </div>
                </div>
              </li>
            );
          })}
        </ul>
      </section>

      <section className="launch-band" aria-labelledby="launch-title" data-reveal>
        <div>
          <h2 id="launch-title">Enter the live console.</h2>
          <p>
            {selectedIds.length > 0
              ? `${selectedIds.length} ${selectedIds.length === 1 ? "subject is" : "subjects are"} ready. The map, event log, telemetry and timeline will run together.`
              : "Select at least one person above to start the digital twin."}
          </p>
        </div>
        <button type="button" className="btn btn-dark" onClick={onLaunch} disabled={selectedIds.length === 0}>
          Launch simulation
          <ArrowRight size={17} />
        </button>
      </section>
    </div>
  );
}
