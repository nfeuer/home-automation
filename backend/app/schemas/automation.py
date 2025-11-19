"""Automation schemas."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class AutomationBase(BaseModel):
    """Base automation schema."""
    name: str
    description: Optional[str] = None
    enabled: bool = True


class AutomationCreate(AutomationBase):
    """Automation creation schema."""
    triggers: List[Dict[str, Any]]
    conditions: Optional[List[Dict[str, Any]]] = []
    actions: List[Dict[str, Any]]
    mode: Optional[str] = "single"
    tags: Optional[List[str]] = []


class AutomationUpdate(BaseModel):
    """Automation update schema."""
    name: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    triggers: Optional[List[Dict[str, Any]]] = None
    conditions: Optional[List[Dict[str, Any]]] = None
    actions: Optional[List[Dict[str, Any]]] = None
    mode: Optional[str] = None
    tags: Optional[List[str]] = None


class AutomationResponse(AutomationBase):
    """Automation response schema."""
    id: int
    triggers: List[Dict[str, Any]]
    conditions: List[Dict[str, Any]]
    actions: List[Dict[str, Any]]
    mode: str
    tags: List[str]
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True
