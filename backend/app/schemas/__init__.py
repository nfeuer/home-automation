"""Pydantic schemas for API validation."""
from .device import DeviceCreate, DeviceUpdate, DeviceResponse
from .automation import AutomationCreate, AutomationUpdate, AutomationResponse
from .scene import SceneCreate, SceneUpdate, SceneResponse

__all__ = [
    "DeviceCreate",
    "DeviceUpdate",
    "DeviceResponse",
    "AutomationCreate",
    "AutomationUpdate",
    "AutomationResponse",
    "SceneCreate",
    "SceneUpdate",
    "SceneResponse",
]
