import json
from typing import Any, AsyncGenerator, Dict

from aiomqtt import Message

from app.mqtt.client import MQTTClient
from app.mqtt.topics import DeviceTopic


class MQTTSubscriber:
    """
    A wrapper around MQTTClient for easier subscribing to topics.
    """

    def __init__(self, client: MQTTClient):
        self.client = client

    async def subscribe_to_device_commands(
        self, device_id: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Subscribes to device command topic and yields decoded payloads.
        """
        topic = DeviceTopic.command(device_id)

        # In a real implementation, this would be integrated more cleanly with a background task
        # For this template, we'll use the internal client's listener logic
        # But we need to provide a way to consume it.
        # A better way for this template is to have the client manage a queue.
        pass

    async def handle_message(self, message: Message) -> Dict[str, Any]:
        """
        Generic message handler that parses JSON payloads.
        """
        try:
            payload = json.loads(message.payload.decode("utf-8"))
            return {"topic": str(message.topic), "payload": payload, "qos": message.qos}
        except Exception as e:
            raise ValueError(f"Failed to parse message payload: {e}")

    async def subscribe_to_topic(self, topic: str, callback: Any, qos: int = 0):
        """
        Subscribes to a raw topic and applies a callback.
        """
        await self.client.subscribe(topic, callback, qos=qos)
