"""Scene schemas."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class SceneBase(BaseModel):
    """Base scene schema."""
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None


class SceneCreate(SceneBase):
    """Scene creation schema."""
    device_states: List[Dict[str, Any]]
    tags: Optional[List[str]] = []


class SceneUpdate(BaseModel):
    """Scene update schema."""
    name: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    device_states: Optional[List[Dict[str, Any]]] = None
    enabled: Optional[bool] = None
    favorite: Optional[bool] = None
    tags: Optional[List[str]] = None


class SceneResponse(SceneBase):
    """Scene response schema."""
    id: int
    device_states: List[Dict[str, Any]]
    enabled: bool
    favorite: bool
    tags: List[str]
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True
