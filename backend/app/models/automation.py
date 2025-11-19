"""Automation model."""
from sqlalchemy import Column, String, Boolean, JSON, Integer, Text, Enum as SQLEnum, ForeignKey
from enum import Enum
from .base import Base, TimestampMixin


class TriggerType(str, Enum):
    """Automation trigger types."""
    TIME = "time"
    DEVICE_STATE = "device_state"
    SENSOR = "sensor"
    SUN = "sun"
    WEBHOOK = "webhook"
    MANUAL = "manual"


class ActionType(str, Enum):
    """Automation action types."""
    DEVICE_CONTROL = "device_control"
    SCENE = "scene"
    NOTIFICATION = "notification"
    WEBHOOK = "webhook"
    DELAY = "delay"


class ExecutionStatus(str, Enum):
    """Automation execution status."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Automation(Base, TimestampMixin):
    """Automation rule model."""

    __tablename__ = "automations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    enabled = Column(Boolean, default=True)

    # Triggers (list of trigger objects)
    triggers = Column(JSON, default=list)

    # Conditions (list of condition objects)
    conditions = Column(JSON, default=list)

    # Actions (list of action objects)
    actions = Column(JSON, default=list)

    # Execution settings
    mode = Column(String, default="single")  # single, parallel, queued, restart
    max_executions = Column(Integer, default=10)

    # Metadata
    tags = Column(JSON, default=list)
    category = Column(String, nullable=True)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "enabled": self.enabled,
            "triggers": self.triggers,
            "conditions": self.conditions,
            "actions": self.actions,
            "mode": self.mode,
            "max_executions": self.max_executions,
            "tags": self.tags,
            "category": self.category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class AutomationExecution(Base, TimestampMixin):
    """Automation execution log."""

    __tablename__ = "automation_executions"

    id = Column(Integer, primary_key=True, index=True)
    automation_id = Column(Integer, ForeignKey("automations.id"), nullable=False)
    status = Column(SQLEnum(ExecutionStatus), default=ExecutionStatus.PENDING)

    # Execution details
    trigger_data = Column(JSON, default=dict)
    execution_log = Column(JSON, default=list)
    error_message = Column(Text, nullable=True)

    # Timing
    started_at = Column(String, nullable=True)
    completed_at = Column(String, nullable=True)
    duration_ms = Column(Integer, nullable=True)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "automation_id": self.automation_id,
            "status": self.status.value if self.status else None,
            "trigger_data": self.trigger_data,
            "execution_log": self.execution_log,
            "error_message": self.error_message,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "duration_ms": self.duration_ms,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
