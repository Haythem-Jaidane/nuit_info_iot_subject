import { useEffect, useState } from "react";
import { TIMELINE_LAST_INDEX } from "../lib/pilot-utils";

export function useTimelinePlayback(initialPlaying = false) {
  const [monthIndex, setMonthIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(initialPlaying);

  useEffect(() => {
    if (!isPlaying) return;
    if (monthIndex >= TIMELINE_LAST_INDEX) {
      setIsPlaying(false);
      return;
    }
    const timer = setInterval(() => {
      setMonthIndex((current) => Math.min(TIMELINE_LAST_INDEX, current + 1));
    }, 1000);
    return () => clearInterval(timer);
  }, [isPlaying, monthIndex]);

  const scrubToMonth = (nextMonthIndex: number) => {
    setMonthIndex(Math.min(TIMELINE_LAST_INDEX, Math.max(0, nextMonthIndex)));
    setIsPlaying(false);
  };

  const togglePlayback = () => {
    if (monthIndex >= TIMELINE_LAST_INDEX) setMonthIndex(0);
    setIsPlaying((playing) => !playing);
  };

  return { monthIndex, isPlaying, setIsPlaying, scrubToMonth, togglePlayback };
}
