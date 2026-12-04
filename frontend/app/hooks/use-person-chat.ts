"use client";

import { useCallback, useRef, useState } from "react";
import type { ChatApiResponse, ChatMessage } from "../types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? (
  process.env.NODE_ENV === "development" ? "http://localhost:8000" : ""
);
const MAX_HISTORY_MESSAGES = 12;
const MAX_CONTENT_LENGTH = 4000;

function makeMessageId(prefix: string): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return `${prefix}-${crypto.randomUUID()}`;
  }
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

export function usePersonChat() {
  const [messagesByPerson, setMessagesByPerson] = useState<Record<string, ChatMessage[]>>({});
  const [pendingByPerson, setPendingByPerson] = useState<Record<string, boolean>>({});
  const [errorByPerson, setErrorByPerson] = useState<Record<string, string | null>>({});
  const [modelByPerson, setModelByPerson] = useState<Record<string, string | null>>({});
  const messagesRef = useRef(messagesByPerson);
  messagesRef.current = messagesByPerson;

  const sendMessage = useCallback(async (
    personId: string,
    rawText: string,
    simDate?: { year: number; month: number },
    simulationContext?: { sessionId: string; personIds: string[] },
  ) => {
    const content = rawText.trim().slice(0, MAX_CONTENT_LENGTH);
    if (!personId || !content || pendingByPerson[personId]) return;

    const priorMessages = messagesRef.current[personId] ?? [];
    const history = priorMessages
      .slice(-MAX_HISTORY_MESSAGES)
      .map((item) => ({
        role: item.role,
        content: item.content.slice(0, MAX_CONTENT_LENGTH),
      }));

    const userMessage: ChatMessage = {
      id: makeMessageId("usr"),
      role: "user",
      content,
      createdAt: new Date().toISOString(),
    };

    setMessagesByPerson((current) => {
      const next = {
        ...current,
        [personId]: [...(current[personId] ?? []), userMessage],
      };
      messagesRef.current = next;
      return next;
    });
    setPendingByPerson((current) => ({ ...current, [personId]: true }));
    setErrorByPerson((current) => ({ ...current, [personId]: null }));

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: content,
          history,
          person_id: personId,
          ...(simulationContext ? {
            simulation_session_id: simulationContext.sessionId,
            simulation_person_ids: simulationContext.personIds,
          } : {}),
          ...(simDate ? { year: simDate.year, month: simDate.month } : {}),
        }),
      });

      if (!response.ok) {
        let detail = `Chat request failed (${response.status})`;
        try {
          const payload = (await response.json()) as { detail?: string };
          if (payload.detail) detail = payload.detail;
        } catch {
          // Keep HTTP status fallback message when body is not JSON.
        }
        throw new Error(detail);
      }

      const data = (await response.json()) as ChatApiResponse;
      const assistantMessage: ChatMessage = {
        id: makeMessageId("ast"),
        role: "assistant",
        content: data.answer,
        createdAt: new Date().toISOString(),
        model: data.model,
        sources: data.sources ?? [],
      };

      setMessagesByPerson((current) => {
        const next = {
          ...current,
          [personId]: [...(current[personId] ?? []), assistantMessage],
        };
        messagesRef.current = next;
        return next;
      });
      setModelByPerson((current) => ({ ...current, [personId]: data.model }));
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unable to reach the subject comms channel.";
      setErrorByPerson((current) => ({ ...current, [personId]: message }));
    } finally {
      setPendingByPerson((current) => ({ ...current, [personId]: false }));
    }
  }, [pendingByPerson]);

  const clearChat = useCallback((personId: string) => {
    setMessagesByPerson((current) => {
      const next = { ...current, [personId]: [] };
      messagesRef.current = next;
      return next;
    });
    setErrorByPerson((current) => ({ ...current, [personId]: null }));
  }, []);

  return {
    messagesByPerson,
    pendingByPerson,
    errorByPerson,
    modelByPerson,
    sendMessage,
    clearChat,
  };
}
