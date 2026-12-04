import { useCallback, useEffect, useRef, useState } from "react";
import { demoPeople, demoPositions, demoTelemetry } from "../data/demo-data";
import { mergeEvents, mergePositions, mergeTelemetry } from "../lib/pilot-utils";
import type { ConnectionState, LivePosition, PersonCreatePayload, PersonProfile, PersonTelemetry, StreamMessage, TimelineEvent } from "../types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? (
  process.env.NODE_ENV === "development" ? "http://localhost:8000" : ""
);
const WS_URL = process.env.NEXT_PUBLIC_WS_URL ?? (
  process.env.NODE_ENV === "development" ? "ws://localhost:8000" : ""
);
const SESSION_PEOPLE_STORAGE_KEY = "universe-twin.session-people";

function readSessionPersonIds(): string[] {
  if (typeof window === "undefined") return [];
  try {
    const value: unknown = JSON.parse(window.sessionStorage.getItem(SESSION_PEOPLE_STORAGE_KEY) ?? "[]");
    return Array.isArray(value) ? value.filter((id): id is string => typeof id === "string") : [];
  } catch {
    return [];
  }
}

function storeSessionPersonIds(personIds: string[]): void {
  if (typeof window === "undefined") return;
  try {
    if (personIds.length === 0) {
      window.sessionStorage.removeItem(SESSION_PEOPLE_STORAGE_KEY);
      return;
    }
    window.sessionStorage.setItem(SESSION_PEOPLE_STORAGE_KEY, JSON.stringify(personIds));
  } catch {
    // The in-memory id list still supports cleanup while the tab remains open.
  }
}

async function deletePersonRequest(personId: string, keepalive = false): Promise<void> {
  const response = await fetch(`${API_URL}/api/people/${encodeURIComponent(personId)}`, {
    method: "DELETE",
    keepalive,
  });
  if (!response.ok && response.status !== 404) {
    throw new Error(`Could not remove person (${response.status})`);
  }
}

export function usePilotData() {
  const [people, setPeople] = useState<PersonProfile[]>(demoPeople);
  const [events, setEvents] = useState<TimelineEvent[]>([]);
  const [positions, setPositions] = useState<LivePosition[]>(demoPositions);
  const [telemetry, setTelemetry] = useState<PersonTelemetry[]>(demoTelemetry);
  const [connection, setConnection] = useState<ConnectionState>("connecting");
  const [sessionPersonIds, setSessionPersonIds] = useState<string[]>([]);
  const sessionPersonIdsRef = useRef<string[]>([]);

  const updateSessionPersonIds = useCallback((personIds: string[]) => {
    const uniqueIds = personIds.filter((personId, index) => personIds.indexOf(personId) === index);
    sessionPersonIdsRef.current = uniqueIds;
    setSessionPersonIds(uniqueIds);
    storeSessionPersonIds(uniqueIds);
  }, []);

  const createPerson = useCallback(async (payload: PersonCreatePayload): Promise<PersonProfile> => {
    const response = await fetch(`${API_URL}/api/people`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      let detail = `Could not save person (${response.status})`;
      try {
        const body = await response.json() as { detail?: string };
        if (body.detail) detail = body.detail;
      } catch {
        // Keep the status-based message if the response is not JSON.
      }
      throw new Error(detail);
    }

    const person = await response.json() as PersonProfile;
    setPeople((current) => current.some((item) => item.id === person.id)
      ? current.map((item) => item.id === person.id ? person : item)
      : [...current, person]);
    updateSessionPersonIds([...sessionPersonIdsRef.current, person.id]);
    setConnection("live");

    try {
      const [positionResponse, telemetryResponse] = await Promise.all([
        fetch(`${API_URL}/api/positions`),
        fetch(`${API_URL}/api/telemetry`),
      ]);
      if (positionResponse.ok) setPositions(await positionResponse.json() as LivePosition[]);
      if (telemetryResponse.ok) setTelemetry(await telemetryResponse.json() as PersonTelemetry[]);
    } catch {
      // Keep the person saved even if the secondary live-data refresh is unavailable.
    }
    return person;
  }, [updateSessionPersonIds]);

  const deletePerson = useCallback(async (personId: string): Promise<void> => {
    await deletePersonRequest(personId);
    setPeople((current) => current.filter((person) => person.id !== personId));
    setPositions((current) => current.filter((position) => position.person_id !== personId));
    setTelemetry((current) => current.filter((item) => item.person_id !== personId));
    setEvents((current) => current.filter((event) => event.person_id !== personId));
    updateSessionPersonIds(sessionPersonIdsRef.current.filter((id) => id !== personId));
  }, [updateSessionPersonIds]);

  const cleanupSessionPeople = useCallback(async (): Promise<string[]> => {
    const personIds = [...sessionPersonIdsRef.current];
    const results = await Promise.allSettled(personIds.map((personId) => deletePerson(personId)));
    return results.flatMap((result, index) => result.status === "rejected" ? [personIds[index]] : []);
  }, [deletePerson]);

  const generateYearEvent = useCallback(async (year: number): Promise<TimelineEvent> => {
    const response = await fetch(`${API_URL}/api/events/year/${year}`, { method: "POST" });
    if (!response.ok) throw new Error(`Year event generation failed (${response.status})`);
    const event = await response.json() as TimelineEvent;
    setEvents((current) => mergeEvents(current, [event]));
    return event;
  }, []);

  useEffect(() => {
    let mounted = true;

    const loadInitialData = async () => {
      try {
        const previousSessionPeople = readSessionPersonIds();
        const cleanupResults = await Promise.allSettled(
          previousSessionPeople.map((personId) => deletePersonRequest(personId)),
        );
        const remainingSessionPeople = cleanupResults.flatMap((result, index) => (
          result.status === "rejected" ? [previousSessionPeople[index]] : []
        ));
        if (mounted) {
          updateSessionPersonIds([...sessionPersonIdsRef.current, ...remainingSessionPeople]);
        }

        const responses = await Promise.all([
          fetch(`${API_URL}/api/people`),
          fetch(`${API_URL}/api/timeline`),
          fetch(`${API_URL}/api/positions`),
          fetch(`${API_URL}/api/telemetry`),
        ]);
        if (responses.some((response) => !response.ok)) throw new Error("API unavailable");

        const [apiPeople, apiEvents, apiPositions, apiTelemetry] = await Promise.all([
          responses[0].json() as Promise<PersonProfile[]>,
          responses[1].json() as Promise<TimelineEvent[]>,
          responses[2].json() as Promise<LivePosition[]>,
          responses[3].json() as Promise<PersonTelemetry[]>,
        ]);

        if (mounted) {
          if (apiPeople.length > 0) {
            const apiPersonIds = new Set(apiPeople.map((person) => person.id));
            setPeople((current) => [
              ...apiPeople,
              ...current.filter((person) => sessionPersonIdsRef.current.includes(person.id) && !apiPersonIds.has(person.id)),
            ]);
          }
          setEvents(mergeEvents([], apiEvents));
          setPositions((current) => mergePositions(
            apiPositions,
            current.filter((position) => sessionPersonIdsRef.current.includes(position.person_id)),
          ));
          setTelemetry((current) => mergeTelemetry(
            apiTelemetry,
            current.filter((item) => sessionPersonIdsRef.current.includes(item.person_id)),
          ));
          setConnection("live");
        }
      } catch {
        if (mounted) setConnection("demo");
      }
    };

    void loadInitialData();
    return () => { mounted = false; };
  }, [updateSessionPersonIds]);

  useEffect(() => {
    const endSessionOnPageExit = () => {
      for (const personId of sessionPersonIdsRef.current) {
        void deletePersonRequest(personId, true).catch(() => {
          // The stored ids are retried the next time this tab opens the app.
        });
      }
    };
    window.addEventListener("pagehide", endSessionOnPageExit);
    return () => window.removeEventListener("pagehide", endSessionOnPageExit);
  }, []);

  useEffect(() => {
    let socket: WebSocket | null = null;
    let reconnectTimer: ReturnType<typeof setTimeout> | undefined;
    let disposed = false;

    const connect = () => {
      if (disposed) return;

      try {
        const socketBase = WS_URL || `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}`;
        socket = new WebSocket(`${socketBase}/ws/stream`);
        socket.onopen = () => { if (!disposed) setConnection("live"); };
        socket.onmessage = (message) => {
          try {
            const payload = JSON.parse(message.data) as StreamMessage;
            handleStreamMessage(payload);
          } catch {
            // Ignore malformed stream data and keep the last known console state.
          }
        };
        socket.onerror = () => socket?.close();
        socket.onclose = () => {
          if (!disposed) {
            setConnection((state) => state === "live" ? "offline" : state);
            reconnectTimer = setTimeout(connect, 5000);
          }
        };
      } catch {
        reconnectTimer = setTimeout(connect, 5000);
      }
    };

    const handleStreamMessage = (payload: StreamMessage) => {
      switch (payload.type) {
        case "snapshot":
          if (payload.events) setEvents((current) => mergeEvents(current, payload.events ?? []));
          if (payload.positions) setPositions((current) => mergePositions(current, payload.positions ?? []));
          if (payload.telemetry) setTelemetry((current) => mergeTelemetry(current, payload.telemetry ?? []));
          break;
        case "timeline_event":
          setEvents((current) => mergeEvents(current, [payload.event]));
          break;
        case "person_position":
          setPositions((current) => mergePositions(current, [payload.position]));
          break;
        case "person_telemetry":
          setTelemetry((current) => mergeTelemetry(current, [payload.telemetry]));
          break;
      }
    };

    connect();
    return () => {
      disposed = true;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      socket?.close();
    };
  }, []);

  return {
    people,
    events,
    positions,
    telemetry,
    connection,
    sessionPersonIds,
    createPerson,
    deletePerson,
    cleanupSessionPeople,
    generateYearEvent,
  };
}
