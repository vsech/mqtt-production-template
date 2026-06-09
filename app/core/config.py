from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Project Settings
    PROJECT_NAME: str = "MQTT Production Template"
    ENVIRONMENT: str = "development"

    # MQTT Settings
    MQTT_BROKER_HOST: str = "mosquitto"
    MQTT_BROKER_PORT: int = 1883
    MQTT_BROKER_USER: str = "user"
    MQTT_BROKER_PASSWORD: str = "password"
    MQTT_CLIENT_ID: str = "fastapi-service"

    # PostgreSQL Settings
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "app_db"
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/app_db"

    # Logging
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
