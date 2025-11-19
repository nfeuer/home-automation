"""Application configuration."""
import os
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
import yaml


class Settings(BaseSettings):
    """Application settings."""

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    SECRET_KEY: str = "change-this-secret-key"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./database/home_automation.db"

    # MQTT
    MQTT_BROKER_HOST: str = "localhost"
    MQTT_BROKER_PORT: int = 1883
    MQTT_USERNAME: Optional[str] = None
    MQTT_PASSWORD: Optional[str] = None
    MQTT_CLIENT_ID: str = "home-automation-hub"

    # Matter
    MATTER_ENABLED: bool = True
    MATTER_VENDOR_ID: int = 0xFFF1
    MATTER_PRODUCT_ID: int = 0x8000
    MATTER_DISCRIMINATOR: int = 3840
    MATTER_PASSCODE: int = 20202021

    # WebSocket
    WS_HEARTBEAT_INTERVAL: int = 30

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/home-automation.log"

    # Security
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8000"
    API_KEY_ENABLED: bool = False
    API_KEY: Optional[str] = None

    # Integrations
    IFTTT_WEBHOOK_KEY: Optional[str] = None
    WEATHER_API_KEY: Optional[str] = None
    TIMEZONE: str = "UTC"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


class Config:
    """Configuration loader from YAML file."""

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = Path(config_path)
        self._config = self._load_config()

    def _load_config(self) -> dict:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            return {}

        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f) or {}

    def get(self, key: str, default=None):
        """Get configuration value by dot-notation key."""
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default

        return value if value is not None else default

    def reload(self):
        """Reload configuration from file."""
        self._config = self._load_config()


# Global instances
settings = Settings()
config = Config()
