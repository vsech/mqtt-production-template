import asyncio
import json
import logging
import random
import sys
from datetime import datetime

import aiomqtt

from app.mqtt.client import MQTTClient
from app.mqtt.publisher import MQTTPublisher
from app.mqtt.topics import DeviceTopic

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("device_simulator")


async def run_device_simulator(device_id: str):
    """
    Simulates an IoT device that:
    1. Sends telemetry every second.
    2. Listens for commands.
    """
    async with MQTTClient(client_id=f"device_{device_id}") as client:
        publisher = MQTTPublisher(client)

        # Subscribe to commands
        async def on_command(message: aiomqtt.Message):
            try:
                payload = json.loads(message.payload.decode())
                logger.info(f"Received command: {payload} on {message.topic}")
                # Simulate response/state change
                await publisher.publish_state(
                    device_id, {"status": "processing", "last_cmd": payload}
                )
            except Exception as e:
                logger.error(f"Failed to handle command: {e}")

        await client.subscribe(
            DeviceTopic.command(device_id).__str__(), on_command, qos=1
        )

        logger.info(f"Device {device_id} simulator started")

        while True:
            # Simulate sensor data
            telemetry = {
                "temperature": round(random.uniform(20.0, 30.0), 2),
                "humidity": round(random.uniform(40.0, 60.0), 2),
                "timestamp": datetime.now().isoformat(),
            }

            try:
                await publisher.publish_telemetry(device_id, telemetry)
                logger.info(f"Published telemetry: {telemetry}")
            except Exception as e:
                logger.error(f"Failed to publish telemetry: {e}")

            await asyncio.sleep(1)


if __name__ == "__main__":
    device_id = sys.argv[1] if len(sys.argv) > 1 else "device_123"
    try:
        asyncio.run(run_device_simulator(device_id))
    except KeyboardInterrupt:
        pass
