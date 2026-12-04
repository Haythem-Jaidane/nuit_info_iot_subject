from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

MIN_YEAR = 2006
MAX_YEAR = 2046
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://backend:8000").rstrip("/")


def _request_backend(path: str, *, method: str = "GET", timeout: float = 45) -> Any:
    request = Request(
        f"{BACKEND_API_URL}{path}",
        data=b"" if method == "POST" else None,
        headers={"Accept": "application/json"},
        method=method,
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read(4096).decode("utf-8", errors="replace")
        try:
            detail = json.loads(detail).get("detail", detail)
        except (json.JSONDecodeError, AttributeError):
            pass
        raise RuntimeError(f"Backend returned HTTP {exc.code}: {detail}") from exc
    except (TimeoutError, URLError) as exc:
        raise RuntimeError(f"Could not reach the twin backend: {exc}") from exc


def _json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def _check_year_range(from_year: int, to_year: int) -> None:
    if not MIN_YEAR <= from_year <= MAX_YEAR or not MIN_YEAR <= to_year <= MAX_YEAR:
        raise ValueError(f"Years must be between {MIN_YEAR} and {MAX_YEAR}.")


mcp = MCPServer(
    "Universe Digital Twin",
    instructions=(
        "Tools for exploring the Universe Digital Twin. Tracked people are fictional simulation "
        "characters; historical achievement records and their sources should be distinguished "
        "from speculative generated events."
    ),
)


@mcp.tool()
def list_tracked_people() -> str:
    """List the fictional people tracked by the digital-twin simulation."""
    return _json_text(_request_backend("/api/people"))


@mcp.tool()
def get_live_positions(person_id: str | None = None) -> str:
    """Get the latest simulated location and movement for all people or one person."""
    positions = _request_backend("/api/positions")
    if person_id:
        positions = [item for item in positions if item.get("person_id") == person_id]
    return _json_text(positions)


@mcp.tool()
def get_live_telemetry(person_id: str | None = None) -> str:
    """Get simulated heartbeat, brain status, oxygen, signal, and EEG telemetry."""
    telemetry = _request_backend("/api/telemetry")
    if person_id:
        telemetry = [item for item in telemetry if item.get("person_id") == person_id]
    return _json_text(telemetry)


@mcp.tool()
def get_timeline_events(
    from_year: int = MIN_YEAR,
    to_year: int = MAX_YEAR,
    query: str | None = None,
    person_id: str | None = None,
    realm: str | None = None,
    limit: int = 100,
) -> str:
    """Search timeline achievements by year, text, tracked person, or realm."""
    _check_year_range(from_year, to_year)
    params: dict[str, str | int] = {"from_year": from_year, "to_year": to_year}
    if query:
        params["q"] = query
    if person_id:
        params["person_id"] = person_id
    if realm:
        params["realm"] = realm
    events = _request_backend(f"/api/timeline?{urlencode(params)}")
    bounded_limit = max(1, min(limit, 200))
    return _json_text(
        {
            "total": len(events),
            "returned": min(len(events), bounded_limit),
            "events": events[:bounded_limit],
        }
    )


@mcp.tool()
def scrape_human_achievement_feeds() -> str:
    """Fetch configured public RSS/Atom feeds and publish new achievements to the shared timeline."""
    return _json_text(_request_backend("/api/events/scrape", method="POST", timeout=60))


@mcp.tool()
def generate_humanity_achievement(year: int) -> str:
    """Generate a year event via backend archive RAG and its configured LLM.

    The backend labels generated speculative events distinctly from history.
    """
    _check_year_range(year, year)
    return _json_text(_request_backend(f"/api/events/year/{year}", method="POST", timeout=180))


if __name__ == "__main__":
    allowed_hosts = [
        value.strip()
        for value in os.getenv(
            "MCP_ALLOWED_HOSTS",
            "localhost:8001,127.0.0.1:8001,[::1]:8001,mcp:8001,universe-twin-mcp:8001",
        ).split(",")
        if value.strip()
    ]
    allowed_origins = [
        value.strip()
        for value in os.getenv(
            "MCP_ALLOWED_ORIGINS",
            "http://localhost:8001,http://127.0.0.1:8001",
        ).split(",")
        if value.strip()
    ]
    security = TransportSecuritySettings(
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )
    mcp.run(
        transport="streamable-http",
        host=os.getenv("MCP_HOST", "0.0.0.0"),
        port=int(os.getenv("MCP_PORT", "8001")),
        transport_security=security,
    )
