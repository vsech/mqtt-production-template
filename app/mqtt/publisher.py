import json
from typing import Any, Dict

from app.mqtt.client import MQTTClient
from app.mqtt.topics import DeviceTopic


class MQTTPublisher:
    """
    A wrapper around MQTTClient for easier publishing of structured data.
    """

    def __init__(self, client: MQTTClient):
        self.client = client

    async def publish_telemetry(self, device_id: str, payload: Dict[str, Any]):
        topic = DeviceTopic.telemetry(device_id)
        await self.client.publish(topic, json.dumps(payload), qos=1)

    async def publish_state(self, device_id: str, payload: Dict[str, Any]):
        topic = DeviceTopic.state(device_id)
        await self.client.publish(topic, json.dumps(payload), qos=1, retain=True)

    async def send_command(self, device_id: str, command: str, params: Dict[str, Any]):
        topic = DeviceTopic.command(device_id)
        payload = {"command": command, "params": params}
        await self.client.publish(topic, json.dumps(payload), qos=2)

    async def publish_event(self, event_type: str, details: Dict[str, Any]):
        import app.mqtt.topics as topics

        topic = topics.SystemTopic.EVENTS
        payload = {"event": event_type, "details": details}
        await self.client.publish(topic, json.dumps(payload), qos=1)
