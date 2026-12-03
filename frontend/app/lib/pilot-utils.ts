import type { LivePosition, PersonTelemetry, TimelineEvent } from "../types";

export const TIMELINE_START_YEAR = 2006;
export const TIMELINE_END_YEAR = 2046;
export const TIMELINE_MONTH_COUNT = (TIMELINE_END_YEAR - TIMELINE_START_YEAR + 1) * 12;
export const TIMELINE_LAST_INDEX = TIMELINE_MONTH_COUNT - 1;

export const mergeEvents = (current: TimelineEvent[], incoming: TimelineEvent[]): TimelineEvent[] => {
  const byId: Record<string, TimelineEvent> = {};
  [...current, ...incoming].forEach((event) => { byId[event.id] = event; });
  return Object.values(byId).sort((a, b) => a.year - b.year || a.date.localeCompare(b.date));
};

export const mergePositions = (current: LivePosition[], incoming: LivePosition[]): LivePosition[] => {
  const byPerson: Record<string, LivePosition> = {};
  [...current, ...incoming].forEach((position) => { byPerson[position.person_id] = position; });
  return Object.values(byPerson);
};

export const mergeTelemetry = (current: PersonTelemetry[], incoming: PersonTelemetry[]): PersonTelemetry[] => {
  const byPerson: Record<string, PersonTelemetry> = {};
  [...current, ...incoming].forEach((item) => { byPerson[item.person_id] = item; });
  return Object.values(byPerson);
};

export const formatTime = (value: string): string => new Date(value).toLocaleTimeString([], {
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
  hour12: false,
});

export const tracePath = (values: number[]): string => {
  const points = values.length ? values : Array.from({ length: 96 }, (_, index) => Math.sin(index * 0.18) * 0.4);
  return points.map((value, index) => `${(index / Math.max(points.length - 1, 1)) * 100},${30 - value * 28}`).join(" ");
};

export const timelineYearMonth = (monthIndex: number): { year: number; month: number } => {
  const clamped = Math.min(TIMELINE_LAST_INDEX, Math.max(0, monthIndex));
  return {
    year: TIMELINE_START_YEAR + Math.floor(clamped / 12),
    month: (clamped % 12) + 1,
  };
};

export const formatTimelineMonth = (monthIndex: number): string => {
  const { year, month } = timelineYearMonth(monthIndex);
  return `${year}.${String(month).padStart(2, "0")}`;
};

export const eventMonthIndex = (event: TimelineEvent): number => {
  const month = Number(event.date.slice(5, 7));
  const normalizedMonth = Number.isFinite(month) ? Math.min(12, Math.max(1, month)) : 1;
  return Math.min(
    TIMELINE_LAST_INDEX,
    Math.max(0, (event.year - TIMELINE_START_YEAR) * 12 + normalizedMonth - 1),
  );
};
