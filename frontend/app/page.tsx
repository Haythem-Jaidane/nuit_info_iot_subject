"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import EventLog from "./components/EventLog";
import IntroConsole from "./components/IntroConsole";
import MapConsole from "./components/MapConsole";
import PersonChatPanel from "./components/PersonChatPanel";
import PilotFooter from "./components/PilotFooter";
import PilotHeader from "./components/PilotHeader";
import TimelinePanel from "./components/TimelinePanel";
import TelemetryRail from "./components/TelemetryRail";
import { demoPeople } from "./data/demo-data";
import { usePersonChat } from "./hooks/use-person-chat";
import { usePilotData } from "./hooks/use-pilot-data";
import { useReveal } from "./hooks/use-reveal";
import { eventMonthIndex, timelineYearMonth } from "./lib/pilot-utils";
import { useTimelinePlayback } from "./hooks/use-timeline-playback";
import type { TimelineEvent } from "./types";

export default function Home() {
  const { people, events, positions, telemetry, connection, generateYearEvent } = usePilotData();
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
  const chatInputRef = useRef<HTMLTextAreaElement>(null);
  const generatedYearsRef = useRef(new Set<number>());

  useReveal(hasLaunched);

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

  const recentEvents = useMemo(
    () => [...filteredEvents]
      .filter((event) => eventMonthIndex(event) <= monthIndex)
      .sort((a, b) => eventMonthIndex(b) - eventMonthIndex(a))
      .slice(0, 9),
    [filteredEvents, monthIndex],
  );

  const selectPerson = (personId: string) => {
    setSelectedPersonId(personId);
    setFollowPerson(true);
  };

  const selectEvent = (event: TimelineEvent) => {
    setSelectedEventId(event.id);
    scrubToMonth(eventMonthIndex(event));
    if (simulatedSet.has(event.person_id)) selectPerson(event.person_id);
  };

  const launchAtEvent = (event: TimelineEvent) => {
    selectEvent(event);
    setIsPlaying(false);
    setHasLaunched(true);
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

  const launchSimulation = () => {
    if (simulatedPersonIds.length === 0) return;
    if (!simulatedSet.has(selectedPersonId)) {
      setSelectedPersonId(simulatedPersonIds[0]);
    }
    setHasLaunched(true);
    setIsPlaying(true);
  };

  const returnToSetup = () => {
    setIsPlaying(false);
    setHasLaunched(false);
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
          onLaunch={launchSimulation}
          onLaunchAtEvent={launchAtEvent}
        />
      ) : (
        <div className="shell console">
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
          <div className="console-grid">
            <EventLog
              events={recentEvents}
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
        showLauncher={hasLaunched}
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
        onSendMessage={sendMessage}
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
