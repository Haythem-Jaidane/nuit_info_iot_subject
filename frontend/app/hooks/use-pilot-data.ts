import { useCallback, useEffect, useState } from "react";
import { demoEvents, demoPeople, demoPositions, demoTelemetry } from "../data/demo-data";
import { mergeEvents, mergePositions, mergeTelemetry } from "../lib/pilot-utils";
import type { ConnectionState, LivePosition, PersonProfile, PersonTelemetry, StreamMessage, TimelineEvent } from "../types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const WS_URL = process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000";

export function usePilotData() {
  const [people, setPeople] = useState<PersonProfile[]>(demoPeople);
  const [events, setEvents] = useState<TimelineEvent[]>(demoEvents);
  const [positions, setPositions] = useState<LivePosition[]>(demoPositions);
  const [telemetry, setTelemetry] = useState<PersonTelemetry[]>(demoTelemetry);
  const [connection, setConnection] = useState<ConnectionState>("connecting");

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
          if (apiPeople.length > 0) setPeople(apiPeople);
          setEvents(mergeEvents([], apiEvents));
          setPositions(apiPositions);
          setTelemetry(apiTelemetry);
          setConnection("live");
        }
      } catch {
        if (mounted) setConnection("demo");
      }
    };

    void loadInitialData();
    return () => { mounted = false; };
  }, []);

  useEffect(() => {
    let socket: WebSocket | null = null;
    let reconnectTimer: ReturnType<typeof setTimeout> | undefined;
    let disposed = false;

    const connect = () => {
      if (disposed) return;

      try {
        socket = new WebSocket(`${WS_URL}/ws/stream`);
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

  return { people, events, positions, telemetry, connection, generateYearEvent };
}
