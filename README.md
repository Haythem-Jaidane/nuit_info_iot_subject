# Universe Digital Twin

A fictional observatory for tracking people and humanity's achievements from 2006 to 2046 across Earth, orbit, the Moon, Mars, and deep space.

The timeline is intentionally fictional. It is seeded in the FastAPI service and can receive additional events through the API or the MQTT topic `universe/timeline`.

## Start the full stack

```bash
docker compose up --build
```

Then open:

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- MQTT: `localhost:1883` (WebSocket listener on `localhost:9001`)

The frontend is a pilot-style console: OpenStreetMap tracking, a 2006–2046 timeline, event logs, heartbeat, brain status, and EGG traces. Timeline playback advances one month per second. Initial history is loaded from the backend, and new MQTT timeline events are forwarded by FastAPI over `/ws/stream`; selecting a timeline event tracks its person on the map and telemetry rail. The backend publishes events to `universe/timeline`, positions to `universe/positions`, and biometric telemetry to `universe/telemetry`; position updates run every four seconds and telemetry updates every second. Off-world positions use fictional Earth relay coordinates so they can still be followed on an Earth map.

## API surface

- `GET /api/timeline?from_year=2006&to_year=2046&realm=Mars`
- `GET /api/people`
- `GET /api/stats`
- `GET /api/positions`
- `GET /api/telemetry`
- `POST /api/events`
- `POST /api/positions`
- `WS /ws/stream`

Example event creation:

```bash
curl -X POST http://localhost:8000/api/events \
  -H 'Content-Type: application/json' \
  -d '{
    "year": 2040,
    "person_id": "aya-petrov",
    "title": "A new listening window",
    "achievement": "Aya opens a protected science channel",
    "summary": "A new non-invasive instrument joins the ocean-world observatory.",
    "impact": "Discovery stays accountable to the world being studied.",
    "location": {
      "label": "Europa Listening Arc",
      "realm": "Deep space",
      "body": "Europa",
      "coordinates": "5.2 AU from Sun",
      "map_x": 92,
      "map_y": 50
    },
    "category": "Discovery",
    "tags": ["Europa", "science"]
  }'
```
