"""Event model."""
from sqlalchemy import Column, String, JSON, Integer, Text, Index
from .base import Base, TimestampMixin


class Event(Base, TimestampMixin):
    """Event log model."""

    __tablename__ = "events"
    __table_args__ = (
        Index('idx_event_type_created', 'event_type', 'created_at'),
        Index('idx_device_id_created', 'device_id', 'created_at'),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String, nullable=False, index=True)
    device_id = Column(String, nullable=True, index=True)
    automation_id = Column(Integer, nullable=True)

    # Event data
    data = Column(JSON, default=dict)
    message = Column(Text, nullable=True)

    # Severity
    severity = Column(String, default="info")  # debug, info, warning, error, critical

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "event_type": self.event_type,
            "device_id": self.device_id,
            "automation_id": self.automation_id,
            "data": self.data,
            "message": self.message,
            "severity": self.severity,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
