"""Scene model."""
from sqlalchemy import Column, String, Boolean, JSON, Integer, Text
from .base import Base, TimestampMixin


class Scene(Base, TimestampMixin):
    """Scene model for device state snapshots."""

    __tablename__ = "scenes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text, nullable=True)
    icon = Column(String, nullable=True)

    # Scene configuration
    # List of {device_id: str, state: dict} objects
    device_states = Column(JSON, default=list)

    # Settings
    enabled = Column(Boolean, default=True)
    favorite = Column(Boolean, default=False)

    # Metadata
    tags = Column(JSON, default=list)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "device_states": self.device_states,
            "enabled": self.enabled,
            "favorite": self.favorite,
            "tags": self.tags,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
