from dataclasses import dataclass

@dataclass(frozen=True)
class DeviceTopic:
    """Topic patterns for device communication."""

    @staticmethod
    def telemetry(device_id: str) -> str:
        return f"devices/{device_id}/telemetry"

    @staticmethod
    def state(device_id: str) -> str:
        return f"devices/{device_id}/state"

    @staticmethod
    def command(device_id: str) -> str:
        return f"devices/{device_id}/command"

@dataclass(frozen=True)
class SystemTopic:
    """Topic patterns for system-wide communication."""

    EVENTS = "system/events"
    ALERTS = "system/alerts"
