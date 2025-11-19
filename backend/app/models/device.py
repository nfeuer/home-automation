"""Device model."""
from sqlalchemy import Column, String, Boolean, JSON, Integer, Enum as SQLEnum
from enum import Enum
from .base import Base, TimestampMixin


class DeviceType(str, Enum):
    """Device types."""
    LIGHT = "light"
    SWITCH = "switch"
    SENSOR = "sensor"
    THERMOSTAT = "thermostat"
    LOCK = "lock"
    CAMERA = "camera"
    PLUG = "plug"
    FAN = "fan"
    COVER = "cover"
    MEDIA_PLAYER = "media_player"
    CLIMATE = "climate"
    VACUUM = "vacuum"
    UNKNOWN = "unknown"


class DeviceProtocol(str, Enum):
    """Device communication protocols."""
    MQTT = "mqtt"
    MATTER = "matter"
    ZIGBEE = "zigbee"
    ZWAVE = "zwave"
    WIFI = "wifi"
    HTTP = "http"
    UPNP = "upnp"


class Device(Base, TimestampMixin):
    """Device model."""

    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    device_type = Column(SQLEnum(DeviceType), default=DeviceType.UNKNOWN)
    protocol = Column(SQLEnum(DeviceProtocol), nullable=False)

    # Location
    room = Column(String, nullable=True)
    zone = Column(String, nullable=True)

    # Status
    online = Column(Boolean, default=False)
    enabled = Column(Boolean, default=True)

    # Device state (JSON for flexibility)
    state = Column(JSON, default=dict)

    # Device capabilities and attributes
    capabilities = Column(JSON, default=list)
    attributes = Column(JSON, default=dict)

    # Connection info
    connection_info = Column(JSON, default=dict)

    # Matter specific
    matter_node_id = Column(String, nullable=True)
    matter_endpoint = Column(Integer, nullable=True)

    # MQTT specific
    mqtt_topic = Column(String, nullable=True)

    # Metadata
    manufacturer = Column(String, nullable=True)
    model = Column(String, nullable=True)
    firmware_version = Column(String, nullable=True)

    # Last communication
    last_seen = Column(String, nullable=True)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "device_id": self.device_id,
            "name": self.name,
            "device_type": self.device_type.value if self.device_type else None,
            "protocol": self.protocol.value if self.protocol else None,
            "room": self.room,
            "zone": self.zone,
            "online": self.online,
            "enabled": self.enabled,
            "state": self.state,
            "capabilities": self.capabilities,
            "attributes": self.attributes,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "firmware_version": self.firmware_version,
            "last_seen": self.last_seen,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
