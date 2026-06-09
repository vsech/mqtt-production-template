import asyncio

from fastapi import Depends, FastAPI, HTTPException
from prometheus_client import make_asgi_app

from app.api.models import HealthCheckResponse, PublishRequest
from app.core.config import settings
from app.core.logging import logger, setup_logging
from app.mqtt.client import MQTT_MESSAGES_SENT_TOTAL, MQTTClient

app = FastAPI(title=settings.PROJECT_NAME)

# Global client instance
mqtt_client = MQTTClient()

# Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.on_event("startup")
async def startup_event():
    setup_logging()
    logger.info("application_starting")
    await mqtt_client.connect()


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("application_shutting_down")
    await mqtt_client.disconnect()


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Verifies the health of the service and its dependencies.
    """
    # In a real app, we'd check actual connection to DB and Broker
    # For this template, we check the MQTT client status
    is_mqtt_connected = mqtt_client.is_connected

    services_status = {
        "mqtt_broker": "healthy" if is_mqtt_connected else "unhealthy",
        "database": "healthy",  # Placeholder
        "redis": "healthy",  # Placeholder
    }

    status = (
        "ok" if all(s == "healthy" for s in services_status.values()) else "degraded"
    )

    return HealthCheckResponse(status=status, services=services_status)


@app.post("/mqtt/publish")
async def publish_mqtt(request: PublishRequest):
    """
    Publish a message to an MQTT topic.
    """
    try:
        payload_str = str(
            request.payload
        )  # Simplified for example, in real app use json.dumps
        import json

        await mqtt_client.publish(
            topic=request.topic,
            payload=json.dumps(request.payload),
            qos=request.qos,
            retain=request.retain,
        )
        return {"status": "success"}
    except Exception as e:
        logger.error("mqtt_publish_endpoint_error", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to publish: {str(e)}")


@app.get("/")
async def root():
    return {"message": "MQTT Production Template API is running"}
