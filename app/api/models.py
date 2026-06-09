from typing import Any, Dict

from pydantic import BaseModel, Field


class PublishRequest(BaseModel):
    topic: str = Field(..., description="The MQTT topic to publish to")
    payload: Dict[str, Any] = Field(..., description="The JSON payload to publish")
    qos: int = Field(default=0, ge=0, le=2)
    retain: bool = Field(default=False)


class HealthCheckResponse(BaseModel):
    status: str
    services: Dict[str, str]
