from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = Field(default="EcoTrack")
    mongodb_uri: str = Field(default="mongodb://mongodb:27017")
    mongodb_db: str = Field(default="ecotrack")
    telemetry_collection: str = Field(default="telemetry")
    alert_temperature_threshold: float = Field(default=40.0)
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)


settings = Settings()
