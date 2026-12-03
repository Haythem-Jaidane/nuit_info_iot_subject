import type { ConnectionState } from "../types";

type PilotFooterProps = {
  positionCount: number;
  telemetryCount: number;
  connection: ConnectionState;
  compact?: boolean;
};

const STATUS: Record<ConnectionState, string> = {
  live: "Link stable",
  demo: "Demo feed",
  offline: "Link lost",
  connecting: "Connecting",
};

export default function PilotFooter({ positionCount, telemetryCount, connection, compact = false }: PilotFooterProps) {
  return (
    <div className="shell">
      <footer className={`site-footer ${compact ? "is-compact" : ""}`}>
        {!compact && <p className="footer-wordmark">A shared record.</p>}

        <div className="footer-top">
          <span>Universe Digital Twin · fictional mission ledger, 2006–2046</span>
          <span>
            {positionCount} tracks · {telemetryCount} biometric channels · {STATUS[connection]}
          </span>
        </div>

        <p className="credits">
          Imagery: Earth city lights by NASA/NOAA via{" "}
          <a href="https://commons.wikimedia.org/wiki/File:Earth%27s_City_Lights_by_DMSP,_1994-1995_(large).jpg" target="_blank" rel="noreferrer">
            Wikimedia Commons
          </a>
          , public domain. ISS and Europa by NASA/JPL-Caltech, public domain. Lunar surface by NASA Surveyor 3, public
          domain. Earth rotation by NASA/GSFC DSCOVR/EPIC, public domain. Korolev crater by{" "}
          <a href="https://commons.wikimedia.org/w/index.php?curid=75209756" target="_blank" rel="noreferrer">
            ESA/DLR/FU Berlin
          </a>
          , CC BY-SA 3.0. All people, events and telemetry are invented.
        </p>

        <div className="app-footer">
          <span>Built for a future that keeps its receipts.</span>
          <span>{new Date().getUTCFullYear()} · Fictional simulation</span>
        </div>
      </footer>
    </div>
  );
}
