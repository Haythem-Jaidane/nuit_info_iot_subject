# Universe Digital Twin MCP server

The MCP server exposes the twin backend to MCP-compatible clients over Streamable HTTP. Its public endpoint defaults to:

```text
http://51.79.172.179:8001/mcp
```

Set `MCP_URL`, `MCP_ALLOWED_HOSTS`, and `MCP_ALLOWED_ORIGINS` in the project `.env` when using a domain or HTTPS. The MCP service calls the backend through the public `BACKEND_URL`.

Tools:

- `list_tracked_people`, `get_live_positions`, and `get_live_telemetry` read the simulation.
- `get_timeline_events` searches achievements by year, text, person, or realm.
- `scrape_human_achievement_feeds` imports configured RSS/Atom feeds through the backend scraper.
- `generate_humanity_achievement` calls the backend's archive-retrieval and LLM flow for one year; generation may use the configured provider and speculative events are labeled by the backend.

Set `EVENT_FEED_URLS` and the LLM provider settings in `backend/.env` for scraping and generation. The MCP service forwards those operations to the backend; its tools do not keep a separate timeline.
