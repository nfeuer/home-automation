"""Device schemas."""
from typing import Optional, Dict, List, Any
from pydantic import BaseModel, Field
from app.models.device import DeviceType, DeviceProtocol


class DeviceBase(BaseModel):
    """Base device schema."""
    name: str
    device_type: Optional[DeviceType] = None
    room: Optional[str] = None
    zone: Optional[str] = None


class DeviceCreate(DeviceBase):
    """Device creation schema."""
    device_id: str
    protocol: DeviceProtocol
    capabilities: Optional[List[str]] = []
    attributes: Optional[Dict[str, Any]] = {}
    connection_info: Optional[Dict[str, Any]] = {}


class DeviceUpdate(BaseModel):
    """Device update schema."""
    name: Optional[str] = None
    device_type: Optional[DeviceType] = None
    room: Optional[str] = None
    zone: Optional[str] = None
    enabled: Optional[bool] = None
    state: Optional[Dict[str, Any]] = None


class DeviceCommandRequest(BaseModel):
    """Device command request schema."""
    command: str
    parameters: Optional[Dict[str, Any]] = {}


class DeviceResponse(DeviceBase):
    """Device response schema."""
    id: int
    device_id: str
    protocol: str
    online: bool
    enabled: bool
    state: Dict[str, Any]
    capabilities: List[str]
    attributes: Dict[str, Any]
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    firmware_version: Optional[str] = None
    last_seen: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True
