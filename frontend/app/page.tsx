"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import EventLog from "./components/EventLog";
import IntroConsole from "./components/IntroConsole";
import MapConsole from "./components/MapConsole";
import PersonChatPanel from "./components/PersonChatPanel";
import PilotFooter from "./components/PilotFooter";
import PilotHeader from "./components/PilotHeader";
import RealmRibbon from "./components/RealmRibbon";
import TimelinePanel from "./components/TimelinePanel";
import TelemetryRail from "./components/TelemetryRail";
import { demoPeople } from "./data/demo-data";
import { usePersonChat } from "./hooks/use-person-chat";
import { usePilotData } from "./hooks/use-pilot-data";
import { useReveal } from "./hooks/use-reveal";
import { eventMonthIndex, timelineYearMonth } from "./lib/pilot-utils";
import { useTimelinePlayback } from "./hooks/use-timeline-playback";
import type { PersonCreatePayload, TimelineEvent } from "./types";

function createSimulationSessionId(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `sim-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

export default function Home() {
  const {
    people,
    events,
    positions,
    telemetry,
    connection,
    sessionPersonIds,
    createPerson,
    cleanupSessionPeople,
    generateYearEvent,
  } = usePilotData();
  const {
    messagesByPerson,
    pendingByPerson,
    errorByPerson,
    modelByPerson,
    sendMessage,
    clearChat,
  } = usePersonChat();
  const { monthIndex, isPlaying, setIsPlaying, scrubToMonth, togglePlayback } = useTimelinePlayback(false);
  const [hasLaunched, setHasLaunched] = useState(false);
  const [simulatedPersonIds, setSimulatedPersonIds] = useState<string[]>(() => demoPeople.map((person) => person.id));
  const [selectedPersonId, setSelectedPersonId] = useState("leila-ben-youssef");
  const [selectedEventId, setSelectedEventId] = useState<string | null>(null);
  const [followPerson, setFollowPerson] = useState(true);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [isEndingSession, setIsEndingSession] = useState(false);
  const [sessionEndError, setSessionEndError] = useState<string | null>(null);
  const [simulationSessionId, setSimulationSessionId] = useState<string | null>(null);
  const [isBriefingOpen, setIsBriefingOpen] = useState(false);
  const [briefingEvent, setBriefingEvent] = useState<TimelineEvent | null>(null);
  const chatInputRef = useRef<HTMLTextAreaElement>(null);
  const briefingDialogRef = useRef<HTMLDialogElement>(null);
  const generatedYearsRef = useRef(new Set<number>());
  const endingSessionRef = useRef(false);

  useReveal(hasLaunched);

  useEffect(() => {
    const dialog = briefingDialogRef.current;
    if (!dialog) return;
    if (isBriefingOpen && !dialog.open) dialog.showModal();
    if (!isBriefingOpen && dialog.open) dialog.close();
  }, [isBriefingOpen]);

  const simulatedSet = useMemo(() => new Set(simulatedPersonIds), [simulatedPersonIds]);
  const filteredPeople = useMemo(
    () => people.filter((person) => simulatedSet.has(person.id)),
    [people, simulatedSet],
  );
  const filteredPositions = useMemo(
    () => positions.filter((position) => simulatedSet.has(position.person_id)),
    [positions, simulatedSet],
  );
  const filteredTelemetry = useMemo(
    () => telemetry.filter((item) => simulatedSet.has(item.person_id)),
    [telemetry, simulatedSet],
  );
  const filteredEvents = useMemo(
    () => events.filter((event) => simulatedSet.has(event.person_id) || event.person_id === "humanity-archive"),
    [events, simulatedSet],
  );

  const activePersonId = simulatedSet.has(selectedPersonId)
    ? selectedPersonId
    : (filteredPositions[0]?.person_id ?? simulatedPersonIds[0] ?? "");
  const activePerson = filteredPeople.find((person) => person.id === activePersonId) ?? filteredPeople[0];
  const selectedPosition = filteredPositions.find((position) => position.person_id === activePersonId);
  const selectedTelemetry = filteredTelemetry.find((item) => item.person_id === activePersonId) ?? filteredTelemetry[0];
  const { year: simYear, month: simMonth } = timelineYearMonth(monthIndex);

  useEffect(() => {
    if (!hasLaunched || connection !== "live" || generatedYearsRef.current.has(simYear)) return;
    generatedYearsRef.current.add(simYear);
    void generateYearEvent(simYear).catch(() => {
      // Allow a retry if the provider is temporarily unavailable and this year is revisited.
      generatedYearsRef.current.delete(simYear);
    });
  }, [connection, generateYearEvent, hasLaunched, simYear]);

  const visibleEvents = useMemo(
    () => [...filteredEvents]
      .filter((event) => eventMonthIndex(event) <= monthIndex)
      .sort((a, b) => eventMonthIndex(b) - eventMonthIndex(a)),
    [filteredEvents, monthIndex],
  );

  const selectPerson = (personId: string) => {
    setSelectedPersonId(personId);
    setFollowPerson(true);
  };

  const addPersonToSession = async (payload: PersonCreatePayload) => {
    const person = await createPerson(payload);
    setSimulatedPersonIds((current) => current.includes(person.id) ? current : [...current, person.id]);
    setSelectedPersonId(person.id);
    setFollowPerson(true);
    setSessionEndError(null);
    return person;
  };

  const selectEvent = (event: TimelineEvent) => {
    setSelectedEventId(event.id);
    scrubToMonth(eventMonthIndex(event));
    if (simulatedSet.has(event.person_id)) selectPerson(event.person_id);
  };

  const startAtEvent = (event: TimelineEvent) => {
    let participants = simulatedPersonIds;
    if (participants.length === 0) {
      const eventPerson = people.find((person) => person.id === event.person_id) ?? people[0];
      participants = eventPerson ? [eventPerson.id] : [];
      if (participants.length > 0) {
        setSimulatedPersonIds(participants);
        setSelectedPersonId(participants[0]);
      }
    }
    selectEvent(event);
    setIsPlaying(false);
    participants.forEach(clearChat);
    setSimulationSessionId(participants.length > 0 ? createSimulationSessionId() : null);
    setHasLaunched(true);
  };

  const launchAtEvent = (event: TimelineEvent) => {
    setBriefingEvent(event);
    setIsBriefingOpen(true);
  };

  const toggleSimulatedPerson = (personId: string) => {
    setSimulatedPersonIds((current) => {
      if (current.includes(personId)) {
        return current.filter((id) => id !== personId);
      }
      setSelectedPersonId(personId);
      return [...current, personId];
    });
  };

  const startSimulation = () => {
    if (simulatedPersonIds.length === 0) return;
    if (!simulatedSet.has(selectedPersonId)) {
      setSelectedPersonId(simulatedPersonIds[0]);
    }
    simulatedPersonIds.forEach(clearChat);
    setSimulationSessionId(createSimulationSessionId());
    setHasLaunched(true);
    setIsPlaying(true);
  };

  const launchSimulation = () => {
    if (simulatedPersonIds.length === 0) return;
    setBriefingEvent(null);
    setIsBriefingOpen(true);
  };

  const confirmBriefing = () => {
    const event = briefingEvent;
    setIsBriefingOpen(false);
    setBriefingEvent(null);
    if (event) {
      startAtEvent(event);
    } else {
      startSimulation();
    }
  };

  const dismissBriefing = () => {
    setIsBriefingOpen(false);
    setBriefingEvent(null);
  };

  const returnToSetup = async () => {
    if (endingSessionRef.current) return;
    endingSessionRef.current = true;
    setIsEndingSession(true);
    setIsPlaying(false);
    setSessionEndError(null);
    const endedPersonIds = new Set(sessionPersonIds);
    try {
      const failedIds = new Set(await cleanupSessionPeople());
      const deletedIds = sessionPersonIds.filter((personId) => !failedIds.has(personId));
      setSimulatedPersonIds((current) => current.filter((personId) => (
        !endedPersonIds.has(personId) || failedIds.has(personId)
      )));
      setSelectedPersonId((current) => deletedIds.includes(current) ? (demoPeople[0]?.id ?? "") : current);
      if (failedIds.size > 0) {
        setSessionEndError(`Could not remove ${failedIds.size} session ${failedIds.size === 1 ? "person" : "people"}. Try ending the session again.`);
        return;
      }
      simulatedPersonIds.forEach(clearChat);
      setSelectedEventId(null);
      setSimulationSessionId(null);
      setHasLaunched(false);
      scrubToMonth(0);
    } catch (error) {
      setSessionEndError(error instanceof Error ? error.message : "Could not end this simulation session.");
    } finally {
      endingSessionRef.current = false;
      setIsEndingSession(false);
    }
  };

  const openPersonChat = (personId?: string) => {
    if (personId) selectPerson(personId);
    setIsChatOpen(true);
    setTimeout(() => chatInputRef.current?.focus(), 80);
  };

  return (
    <main>
      <PilotHeader
        connection={connection}
        mode={hasLaunched ? "console" : "intro"}
        selectedCount={hasLaunched ? simulatedPersonIds.length : undefined}
        onOpenSetup={hasLaunched ? returnToSetup : undefined}
        isEndingSession={isEndingSession}
      />

      {!hasLaunched ? (
        <IntroConsole
          people={people}
          positions={positions}
          telemetry={telemetry}
          events={events}
          selectedIds={simulatedPersonIds}
          onTogglePerson={toggleSimulatedPerson}
          onSelectGroup={setSimulatedPersonIds}
          onChatWithPerson={(personId) => openPersonChat(personId)}
          onCreatePerson={addPersonToSession}
          onLaunch={launchSimulation}
          onLaunchAtEvent={launchAtEvent}
        />
      ) : (
        <div className="shell console">
          {sessionEndError && <p className="session-end-error" role="alert">{sessionEndError}</p>}
          <TimelinePanel
            events={filteredEvents}
            monthIndex={monthIndex}
            isPlaying={isPlaying}
            activePersonName={activePerson?.name}
            selectedEventId={selectedEventId}
            onScrub={scrubToMonth}
            onTogglePlayback={togglePlayback}
            onSelectEvent={selectEvent}
          />
          <RealmRibbon />
          <div className="console-grid">
            <EventLog
              events={visibleEvents}
              connectionIsLive={connection === "live"}
              selectedEventId={selectedEventId}
              onSelectEvent={selectEvent}
            />
            <MapConsole
              positions={filteredPositions}
              selectedPosition={selectedPosition}
              selectedPersonId={activePersonId}
              followPerson={followPerson}
              onSelectPerson={selectPerson}
              onToggleFollow={() => setFollowPerson((current) => !current)}
              onOpenChat={(personId) => openPersonChat(personId)}
            />
            <TelemetryRail telemetry={selectedTelemetry} onOpenChat={() => openPersonChat(activePersonId)} />
          </div>
        </div>
      )}

      <dialog
        ref={briefingDialogRef}
        className="impostor-modal"
        aria-labelledby="impostor-modal-title"
        aria-describedby="impostor-modal-description"
        onCancel={(event) => {
          event.preventDefault();
          dismissBriefing();
        }}
        onClick={(event) => {
          if (event.target === event.currentTarget) dismissBriefing();
        }}
      >
        <div className="impostor-modal-content">
          <div className="impostor-modal-kicker">
            <span className="impostor-modal-signal" aria-hidden="true" />
            Crew review <span>·</span> briefing
          </div>
          <h2 id="impostor-modal-title">One crew member is hiding something.</h2>
          <p className="impostor-modal-lead" id="impostor-modal-description">
            Interview the subjects and compare their accounts to identify who does not belong.
          </p>
          <div className="impostor-modal-objective">
            <span>YOUR OBJECTIVE</span>
            <p>Ask about their histories, roles, and shared milestones. Look for details that do not line up.</p>
          </div>
          <div className="impostor-modal-actions">
            <button type="button" className="btn btn-ghost" onClick={dismissBriefing}>
              Not now
            </button>
            <button type="button" className="btn btn-primary" onClick={confirmBriefing} autoFocus>
              Start the simulation <span aria-hidden="true">→</span>
            </button>
          </div>
        </div>
      </dialog>

      <PersonChatPanel
        people={filteredPeople}
        activePerson={activePerson}
        activePosition={selectedPosition}
        activeTelemetry={selectedTelemetry}
        events={filteredEvents}
        simYear={simYear}
        simMonth={simMonth}
        connection={connection}
        isOpen={isChatOpen}
        showLauncher={false}
        messagesByPerson={messagesByPerson}
        pendingByPerson={pendingByPerson}
        errorByPerson={errorByPerson}
        modelByPerson={modelByPerson}
        onToggleOpen={() => {
          setIsChatOpen((open) => {
            const next = !open;
            if (next) setTimeout(() => chatInputRef.current?.focus(), 80);
            return next;
          });
        }}
        onClose={() => setIsChatOpen(false)}
        onSelectPerson={selectPerson}
        onSendMessage={(personId, message, simDate) => sendMessage(
          personId,
          message,
          simDate,
          simulationSessionId
            ? { sessionId: simulationSessionId, personIds: simulatedPersonIds }
            : undefined,
        )}
        onClearChat={clearChat}
        inputRef={chatInputRef}
      />

      <PilotFooter
        positionCount={filteredPositions.length}
        telemetryCount={filteredTelemetry.length}
        connection={connection}
        compact={hasLaunched}
      />
    </main>
  );
}
