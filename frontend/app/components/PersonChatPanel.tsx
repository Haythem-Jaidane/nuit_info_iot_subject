"use client";

import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import { ExternalLink, MessageSquare, Send, Trash2, X } from "lucide-react";
import { formatTime } from "../lib/pilot-utils";
import type {
  ChatMessage,
  ConnectionState,
  LivePosition,
  PersonProfile,
  PersonTelemetry,
  TimelineEvent,
} from "../types";

type PersonChatPanelProps = {
  people: PersonProfile[];
  activePerson: PersonProfile | undefined;
  activePosition: LivePosition | undefined;
  activeTelemetry: PersonTelemetry | undefined;
  events: TimelineEvent[];
  simYear: number;
  simMonth: number;
  connection: ConnectionState;
  isOpen: boolean;
  showLauncher?: boolean;
  messagesByPerson: Record<string, ChatMessage[]>;
  pendingByPerson: Record<string, boolean>;
  errorByPerson: Record<string, string | null>;
  modelByPerson: Record<string, string | null>;
  onToggleOpen: () => void;
  onClose: () => void;
  onSelectPerson: (personId: string) => void;
  onSendMessage: (personId: string, message: string, simDate?: { year: number; month: number }) => Promise<void>;
  onClearChat: (personId: string) => void;
  inputRef?: React.RefObject<HTMLTextAreaElement>;
};

export default function PersonChatPanel({
  people,
  activePerson,
  activePosition,
  activeTelemetry,
  events,
  simYear,
  simMonth,
  connection,
  isOpen,
  showLauncher = true,
  messagesByPerson,
  pendingByPerson,
  errorByPerson,
  modelByPerson,
  onToggleOpen,
  onClose,
  onSelectPerson,
  onSendMessage,
  onClearChat,
  inputRef,
}: PersonChatPanelProps) {
  const [draftsByPerson, setDraftsByPerson] = useState<Record<string, string>>({});
  const threadEndRef = useRef<HTMLDivElement>(null);

  const personId = activePerson?.id ?? "";
  const messages = personId ? (messagesByPerson[personId] ?? []) : [];
  const isPending = personId ? Boolean(pendingByPerson[personId]) : false;
  const error = personId ? (errorByPerson[personId] ?? null) : null;
  const activeModel = personId ? (modelByPerson[personId] ?? null) : null;
  const draft = personId ? (draftsByPerson[personId] ?? "") : "";

  const personEvents = events.filter((event) => event.person_id === personId);
  const latestEvent = personEvents.length > 0 ? personEvents[personEvents.length - 1] : undefined;

  useEffect(() => {
    if (!isOpen) return;
    if (messages.length === 0 && !isPending) return;
    threadEndRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [isOpen, personId, messages.length, isPending]);

  useEffect(() => {
    if (!isOpen) return;
    const handleEscape = (event: globalThis.KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };
    window.addEventListener("keydown", handleEscape);
    return () => window.removeEventListener("keydown", handleEscape);
  }, [isOpen, onClose]);

  if (!activePerson) return null;

  const starterPrompts = [
    "Summarize your milestones from 2006 to 2046.",
    "Report your current location and vitals.",
    latestEvent
      ? `Tell me about "${latestEvent.title}" (${latestEvent.year}).`
      : `What is your mission as ${activePerson.role.toLowerCase()}?`,
  ];

  const updateDraft = (value: string) => {
    setDraftsByPerson((current) => ({ ...current, [personId]: value }));
  };

  const submitDraft = async () => {
    const trimmed = draft.trim();
    if (!trimmed || isPending) return;
    updateDraft("");
    await onSendMessage(personId, trimmed, { year: simYear, month: simMonth });
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    void submitDraft();
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void submitDraft();
    }
  };

  return (
    <div className="chat-root">
      {isOpen && (
        <section id="subject-comms" className="chat-drawer" aria-label={`${activePerson.name} chat`}>
          <header className="chat-head">
            <div className="chat-title">
              <span className="realm-dot" style={{ background: activePerson.accent }} aria-hidden="true" />
              <div>
                <h2>{activePerson.name}</h2>
                <p>{activePerson.call_sign} · subject channel</p>
              </div>
            </div>

            <div className="chat-controls">
              <span className="chat-model">{activeModel ? activeModel.toUpperCase() : "Gemini"}</span>
              {messages.length > 0 && (
                <button
                  type="button"
                  className="icon-btn"
                  onClick={() => onClearChat(personId)}
                  disabled={isPending}
                  title={`Clear ${activePerson.name}'s chat history`}
                  aria-label={`Clear ${activePerson.name} chat`}
                >
                  <Trash2 size={15} />
                </button>
              )}
              <button type="button" className="icon-btn" onClick={onClose} title="Close chat" aria-label="Close chat">
                <X size={16} />
              </button>
            </div>
          </header>

          <div className="chat-tabs" role="tablist" aria-label="Switch subject chat">
            {people.map((person) => {
              const isSelected = person.id === activePerson.id;
              const count = (messagesByPerson[person.id] ?? []).length;
              const personBusy = Boolean(pendingByPerson[person.id]);

              return (
                <button
                  key={person.id}
                  type="button"
                  role="tab"
                  aria-selected={isSelected}
                  className={`chat-tab ${isSelected ? "is-active" : ""}`}
                  onClick={() => onSelectPerson(person.id)}
                >
                  <span className="realm-dot" style={{ background: person.accent }} aria-hidden="true" />
                  <span>{person.call_sign}</span>
                  <span className="chat-tab-name">{person.name}</span>
                  {personBusy ? (
                    <span className="status-dot" aria-label="Receiving response" />
                  ) : count > 0 ? (
                    <span className="chat-count">{count}</span>
                  ) : null}
                </button>
              );
            })}
          </div>

          <div className="chat-context">
            <span>Sim {simYear}.{simMonth.toLocaleString("en-US", { minimumIntegerDigits: 2, useGrouping: false })}</span>
            <span>{activePerson.role}</span>
            <span>{activePosition ? `${activePosition.realm} · ${activePosition.label}` : activePerson.origin}</span>
            <span>
              {activeTelemetry
                ? `${activeTelemetry.heartbeat_bpm} BPM · ${activeTelemetry.brain_status}`
                : `${personEvents.length} records`}
            </span>
            <span className={`chat-status ${connection === "live" ? "is-live" : ""}`}>
              {connection === "live" ? "Live" : connection}
            </span>
          </div>

          <div className="chat-thread" role="log" aria-live="polite" aria-label={`${activePerson.name} conversation`}>
            {messages.length === 0 ? (
              <div className="chat-empty">
                <p className="chat-empty-title">Direct channel to {activePerson.name}.</p>
                <p className="chat-empty-copy">{activePerson.bio} Ask a question or start with one of these.</p>
                <div className="chat-starters">
                  <span className="chat-starters-label">Suggested prompts</span>
                  {starterPrompts.map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      className="chat-starter"
                      disabled={isPending}
                      onClick={() => void onSendMessage(personId, prompt, { year: simYear, month: simMonth })}
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <article key={message.id} className={`chat-bubble ${message.role === "user" ? "is-user" : "is-assistant"}`}>
                  <header className="chat-bubble-meta">
                    <span>{message.role === "user" ? "You" : `${activePerson.call_sign} · ${activePerson.name}`}</span>
                    <time>{formatTime(message.createdAt)}</time>
                  </header>
                  <div className="chat-bubble-body">{message.content}</div>
                  {message.sources && message.sources.length > 0 && (
                    <footer className="chat-bubble-sources">
                      {message.sources.map((url) => (
                        <a key={url} href={url} target="_blank" rel="noreferrer">
                          <ExternalLink size={11} />
                          {url}
                        </a>
                      ))}
                    </footer>
                  )}
                </article>
              ))
            )}

            {isPending && (
              <div className="chat-pending">
                <span className="status-dot" aria-hidden="true" />
                Receiving transmission from {activePerson.call_sign}...
              </div>
            )}

            {error && (
              <div className="chat-error" role="alert">
                <strong>Connection error.</strong> {error}
              </div>
            )}

            <div ref={threadEndRef} />
          </div>

          <form className="chat-composer" onSubmit={handleSubmit}>
            <textarea
              ref={inputRef}
              className="chat-input"
              rows={2}
              value={draft}
              onChange={(event) => updateDraft(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={`Message ${activePerson.name}...`}
              aria-label={`Message ${activePerson.name}`}
              maxLength={4000}
              disabled={isPending}
            />
            <button type="submit" className="btn btn-primary chat-send" disabled={isPending || draft.trim().length === 0}>
              <Send size={15} />
              Send
            </button>
          </form>
        </section>
      )}

      {showLauncher && (
        <button
          type="button"
          className={`chat-launcher ${isOpen ? "is-open" : ""}`}
          onClick={onToggleOpen}
          aria-expanded={isOpen}
          aria-controls="subject-comms"
          title={`Chat with ${activePerson.name}`}
        >
          {isOpen ? <X size={17} /> : <MessageSquare size={17} />}
          <span>{isOpen ? "Close chat" : `Chat with ${activePerson.name}`}</span>
          {!isOpen && messages.length > 0 && <span className="chat-launcher-count">{messages.length}</span>}
        </button>
      )}
    </div>
  );
}
