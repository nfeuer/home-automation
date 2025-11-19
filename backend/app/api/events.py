"""Event API routes."""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.event import Event

router = APIRouter(prefix="/events", tags=["events"])


@router.get("/")
async def get_events(
    event_type: Optional[str] = None,
    device_id: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = Query(100, le=1000),
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """Get events with optional filters."""
    query = select(Event).order_by(Event.created_at.desc())

    if event_type:
        query = query.where(Event.event_type == event_type)

    if device_id:
        query = query.where(Event.device_id == device_id)

    if severity:
        query = query.where(Event.severity == severity)

    query = query.limit(limit).offset(offset)

    result = await db.execute(query)
    events = result.scalars().all()

    return [event.to_dict() for event in events]


@router.get("/{event_id}")
async def get_event(event_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific event."""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()

    if not event:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Event not found")

    return event.to_dict()
