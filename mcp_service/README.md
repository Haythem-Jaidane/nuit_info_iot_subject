# Universe Digital Twin MCP server

The MCP server exposes the twin backend to MCP-compatible clients over Streamable HTTP:

```text
http://localhost:8001/mcp
```

Start it with the rest of the stack using `docker compose up --build`. The host port is bound to loopback by default. Containers on the Compose network can use `http://mcp:8001/mcp`.

Tools:

- `list_tracked_people`, `get_live_positions`, and `get_live_telemetry` read the simulation.
- `get_timeline_events` searches achievements by year, text, person, or realm.
- `scrape_human_achievement_feeds` imports configured RSS/Atom feeds through the backend scraper.
- `generate_humanity_achievement` calls the backend's archive-retrieval and LLM flow for one year; generation may use the configured provider and speculative events are labeled by the backend.

Set `EVENT_FEED_URLS` and the LLM provider settings in `backend/.env` for scraping and generation. The MCP service forwards those operations to the backend; its tools do not keep a separate timeline.
