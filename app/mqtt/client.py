import asyncio
from typing import Any, Optional

import aiomqtt
import structlog
from prometheus_client import Counter

from app.core.config import settings

logger = structlog.get_logger()

# Metrics
MQTT_MESSAGES_SENT_TOTAL = Counter(
    "mqtt_messages_sent_total", "Total number of messages sent to MQTT"
)
MQTT_MESSAGES_RECEIVED_TOTAL = Counter(
    "mqtt_messages_received_total", "Total number of messages received from MQTT"
)
MQTT_PUBLISH_ERRORS_TOTAL = Counter(
    "mqtt_publish_errors_total", "Total number of errors during MQTT publishing"
)
MQTT_RECONNECTS_TOTAL = Counter(
    "mqtt_reconnects_total", "Total number of MQTT reconnections"
)


class MQTTClient:
    """
    Asynchronous MQTT Client with automatic reconnection and exponential backoff.
    """

    def __init__(
        self,
        client_id: str = settings.MQTT_CLIENT_ID,
        hostname: str = settings.MQTT_BROKER_HOST,
        port: int = settings.MQTT_BROKER_PORT,
        username: Optional[str] = settings.MQTT_BROKER_USER,
        password: Optional[str] = settings.MQTT_BROKER_PASSWORD,
    ):
        self.client_id = client_id
        self.hostname = hostname
        self.port = port
        self.username = username
        self.password = password
        self.client: Optional[aiomqtt.Client] = None
        self._running = False
        self._connected = False
        self._connection_lock = asyncio.Lock()

    @property
    def is_connected(self) -> bool:
        return self._connected and self.client is not None

    async def _open_client(self) -> None:
        client = aiomqtt.Client(
            hostname=self.hostname,
            port=self.port,
            username=self.username,
            password=self.password,
            identifier=self.client_id,
        )
        await client.__aenter__()
        self.client = client
        self._connected = True

    async def _close_client(self) -> None:
        client = self.client
        self.client = None
        self._connected = False

        if client:
            try:
                await client.__aexit__(None, None, None)
            except Exception as e:
                logger.warning(
                    "mqtt_disconnect_error", client_id=self.client_id, error=str(e)
                )

    async def connect(self, retry_forever: bool = True):
        """Establishes connection with exponential backoff."""
        self._running = True
        attempt = 0
        while self._running:
            try:
                async with self._connection_lock:
                    if self.is_connected:
                        return

                    await self._open_client()
                    logger.info("mqtt_connected", client_id=self.client_id)
                    return
            except aiomqtt.MqttError as e:
                self._connected = False
                attempt += 1
                if not retry_forever:
                    raise ConnectionError(
                        f"Failed to connect to MQTT broker: {e}"
                    ) from e

                delay = min(2**attempt, 60)
                logger.warning(
                    "mqtt_connection_failed_retrying",
                    error=str(e),
                    attempt=attempt,
                    delay=delay,
                )
                MQTT_RECONNECTS_TOTAL.inc()
                await asyncio.sleep(delay)

    async def publish(
        self, topic: str, payload: str, qos: int = 0, retain: bool = False
    ):
        """Publishes a message to the specified topic."""
        if not self.is_connected:
            await self.connect(retry_forever=False)

        for attempt in range(2):
            client = self.client
            if not client or not self.is_connected:
                MQTT_PUBLISH_ERRORS_TOTAL.inc()
                raise ConnectionError("MQTT client is not connected")

            try:
                await client.publish(topic, payload, qos=qos, retain=retain)
                MQTT_MESSAGES_SENT_TOTAL.inc()
                return
            except Exception as e:
                MQTT_PUBLISH_ERRORS_TOTAL.inc()
                logger.warning(
                    "mqtt_publish_error",
                    topic=topic,
                    error=str(e),
                    attempt=attempt + 1,
                )

                async with self._connection_lock:
                    if self.client is client:
                        await self._close_client()

                if attempt == 0:
                    await self.connect(retry_forever=False)
                    continue

                logger.error("mqtt_publish_failed", topic=topic, error=str(e))
                raise

    async def subscribe(self, topic: str, callback: Any, qos: int = 0):
        """Subscribes to a topic and triggers the callback on message."""
        if not self.client or not self.is_connected:
            raise ConnectionError("MQTT client is not connected")

        async def _message_handler(message: aiomqtt.Message):
            MQTT_MESSAGES_RECEIVED_TOTAL.inc()
            try:
                await callback(message)
            except Exception as e:
                logger.error(
                    "mqtt_callback_error", topic=str(message.topic), error=str(e)
                )

        await self.client.subscribe(topic, qos=qos)
        # This is a simplification. In a real app, we'd manage the listener loop more carefully.
        # For the template, we'll assume the listener is managed elsewhere or we use the client directly.
        # We'll use a pattern where we pass the message handler to a long-running task.
        asyncio.create_task(self._message_handler_loop(topic, _message_handler))

    async def _message_handler_loop(self, topic: str, handler: Any):
        """Internal loop to process incoming messages."""
        async for message in self.client.messages:
            if str(message.topic) == topic:
                await handler(message)

    async def disconnect(self):
        """Closes the connection."""
        async with self._connection_lock:
            if self.client:
                await self._close_client()
                logger.info("mqtt_disconnected", client_id=self.client_id)

    async def __aenter__(self):
        self._running = True
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self._running = False
        await self.disconnect()
