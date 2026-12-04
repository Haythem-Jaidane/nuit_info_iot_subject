from __future__ import annotations

import asyncio
import json
import os
from typing import Any, Callable, Coroutine
from urllib.parse import urlsplit
from uuid import uuid4

import paho.mqtt.client as mqtt

from ..models import PersonPosition, PersonTelemetry, TimelineEvent
from .event_service import EventService
from .position_service import PositionService
from .stream_service import ConnectionManager
from .telemetry_service import TelemetryService


class MqttService:
    def __init__(
        self,
        events: EventService,
        positions: PositionService,
        telemetry: TelemetryService,
        connections: ConnectionManager,
    ) -> None:
        mqtt_url = os.getenv("MQTT_URL") or "mqtts://broker.hivemq.com:8883"
        parsed_url = urlsplit(mqtt_url)
        if parsed_url.scheme not in {"mqtt", "mqtts"} or not parsed_url.hostname:
            raise ValueError("MQTT_URL must be an mqtt:// or mqtts:// URL with a hostname")
        self.host = parsed_url.hostname
        self.port = parsed_url.port or (8883 if parsed_url.scheme == "mqtts" else 1883)
        self.use_tls = parsed_url.scheme == "mqtts"
        self.event_topic = os.getenv("MQTT_TOPIC", "universe/timeline")
        self.position_topic = os.getenv("POSITION_TOPIC", "universe/positions")
        self.telemetry_topic = os.getenv("TELEMETRY_TOPIC", "universe/telemetry")
        self.events = events
        self.positions = positions
        self.telemetry = telemetry
        self.connections = connections
        self.connected = False
        self._loop: asyncio.AbstractEventLoop | None = None
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"universe-twin-{uuid4().hex[:8]}",
        )
        if self.use_tls:
            self.client.tls_set()
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message

    def start(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop
        try:
            self.client.connect(self.host, self.port, 60)
            self.client.loop_start()
        except Exception as exc:
            print(f"MQTT unavailable ({exc}); API remains available in local mode.", flush=True)

    def stop(self) -> None:
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            pass

    def _publish(self, topic: str, value: TimelineEvent | PersonPosition | PersonTelemetry) -> None:
        if self.connected:
            self.client.publish(topic, json.dumps(value.model_dump(mode="json")), qos=1, retain=False)

    def publish_event(self, event: TimelineEvent) -> None:
        self._publish(self.event_topic, event)

    def publish_position(self, position: PersonPosition) -> None:
        self._publish(self.position_topic, position)

    def publish_telemetry(self, telemetry: PersonTelemetry) -> None:
        self._publish(self.telemetry_topic, telemetry)

    def _on_connect(self, client: mqtt.Client, userdata: Any, flags: Any, reason_code: Any, properties: Any) -> None:
        self.connected = True
        client.subscribe([(self.event_topic, 1), (self.position_topic, 1), (self.telemetry_topic, 1)])
        print(
            f"MQTT connected to {self.host}:{self.port} on {self.event_topic}, {self.position_topic}, and {self.telemetry_topic}",
            flush=True,
        )

    def _schedule_broadcast(self, coroutine_factory: Callable[[], Coroutine[Any, Any, None]]) -> None:
        if self._loop is not None:
            asyncio.run_coroutine_threadsafe(coroutine_factory(), self._loop)

    def _on_message(self, client: mqtt.Client, userdata: Any, message: mqtt.MQTTMessage) -> None:
        if message.topic == self.telemetry_topic:
            try:
                telemetry = PersonTelemetry.model_validate_json(message.payload)
            except Exception as exc:
                print(f"Ignoring malformed MQTT telemetry: {exc}", flush=True)
                return
            if self.telemetry.upsert(telemetry):
                self._schedule_broadcast(lambda: self.connections.broadcast_telemetry(telemetry))
            return

        if message.topic == self.position_topic:
            try:
                position = PersonPosition.model_validate_json(message.payload)
            except Exception as exc:
                print(f"Ignoring malformed MQTT position: {exc}", flush=True)
                return
            if self.positions.upsert(position):
                self._schedule_broadcast(lambda: self.connections.broadcast_position(position))
            return

        try:
            event = TimelineEvent.model_validate_json(message.payload)
        except Exception as exc:
            print(f"Ignoring malformed MQTT event: {exc}", flush=True)
            return
        if self.events.store.add(event):
            self._schedule_broadcast(lambda: self.connections.broadcast_event(event))
