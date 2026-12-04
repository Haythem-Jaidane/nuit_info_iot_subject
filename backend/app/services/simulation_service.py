from __future__ import annotations

import asyncio
import math
from datetime import datetime, timezone

from ..models import PersonPosition, PositionPoint
from ..seed_data import egg_wave
from .mqtt_service import MqttService
from .position_service import PositionService
from .stream_service import ConnectionManager
from .telemetry_service import TelemetryService


class SimulationService:
    def __init__(
        self,
        positions: PositionService,
        telemetry: TelemetryService,
        mqtt_service: MqttService,
        connections: ConnectionManager,
    ) -> None:
        self.positions = positions
        self.telemetry = telemetry
        self.mqtt = mqtt_service
        self.connections = connections

    async def run_positions(self) -> None:
        tick = 0
        while True:
            await asyncio.sleep(4)
            tick += 1
            now = datetime.now(timezone.utc).isoformat()
            for index, current in enumerate(self.positions.all()):
                anchor_lat, anchor_lon = self.positions.anchors.get(
                    current.person_id, (current.latitude, current.longitude)
                )
                phase = tick * 0.18 + index * 0.82
                amplitude = 0.018 if current.realm == "Earth" else 0.12
                latitude = max(-89.5, min(89.5, anchor_lat + math.sin(phase) * amplitude))
                longitude = max(-179.5, min(179.5, anchor_lon + math.cos(phase) * amplitude * 1.8))
                trail = [*current.trail, PositionPoint(latitude=current.latitude, longitude=current.longitude, recorded_at=current.updated_at)][-24:]
                updated = current.model_copy(
                    update={
                        "latitude": latitude,
                        "longitude": longitude,
                        "heading": (math.degrees(math.atan2(latitude - current.latitude, longitude - current.longitude)) + 360) % 360,
                        "updated_at": now,
                        "trail": trail,
                    }
                )
                if self.positions.upsert(updated):
                    self.mqtt.publish_position(updated)
                    await self.connections.broadcast_position(updated)

    async def run_telemetry(self) -> None:
        tick = 0
        statuses = ["CALM", "FOCUSED", "DEEP FOCUS", "MONITOR"]
        while True:
            await asyncio.sleep(1)
            tick += 1
            now = datetime.now(timezone.utc).isoformat()
            for index, current in enumerate(self.telemetry.all()):
                phase = tick * 0.21 + index * 0.75
                updated = current.model_copy(
                    update={
                        "heartbeat_bpm": max(48, min(120, round(68 + 5 * math.sin(phase) + (index % 3)))),
                        "brain_status": statuses[(tick // 12 + index) % len(statuses)],
                        "brain_load": round(50 + 30 * (math.sin(phase * 0.7 + 1) + 1) / 2),
                        "oxygen_pct": round(97.2 + 0.4 * math.sin(phase), 1),
                        "signal_quality": round(86 + 10 * (math.sin(phase * 0.6) + 1) / 2),
                        "egg_trace": egg_wave(phase),
                        "updated_at": now,
                    }
                )
                if self.telemetry.upsert(updated):
                    self.mqtt.publish_telemetry(updated)
                    await self.connections.broadcast_telemetry(updated)
