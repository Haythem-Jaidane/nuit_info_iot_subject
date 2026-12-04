# Universe Digital Twin

A fictional observatory for tracking people and humanity's achievements from 2006 to 2046 across Earth, orbit, the Moon, Mars, and deep space.

The timeline is intentionally fictional and starts without fixed event records. Events can be generated during a simulation or added through the API or the MQTT topic `universe/timeline`.

## Start the full stack

```bash
cp -n .env.example .env
cp -n backend/.env.example backend/.env
docker compose up --build
```

Then open:

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- MQTT: `broker.hivemq.com:8883` (TLS); WebSocket clients can use `broker.hivemq.com:8884` (TLS)

For a server deployment, set the public frontend, backend, WebSocket, MQTT, and MCP URLs in [.env.example](./.env.example), then copy it to `.env`. Set provider credentials in `backend/.env`. The backend connects to HiveMQ over TLS and stores database records in SQLite on a persistent volume, so no PostgreSQL or local MQTT service is needed.

## Kubernetes deployment

Kustomize manifests and deployment instructions are in [infra/k8s/README.md](./infra/k8s/README.md).

The frontend is a pilot-style console: OpenStreetMap tracking, a 2006–2046 timeline, event logs, heartbeat, brain status, and EGG traces. Timeline playback advances one month per second. The event log starts empty; generated and MQTT timeline events are forwarded by FastAPI over `/ws/stream`. Selecting a timeline event tracks its person on the map and telemetry rail. The backend publishes events to `universe/timeline`, positions to `universe/positions`, and biometric telemetry to `universe/telemetry`; position updates run every four seconds and telemetry updates every second. Off-world positions use fictional Earth relay coordinates so they can still be followed on an Earth map.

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
