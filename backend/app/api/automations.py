"""Automation API routes."""
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.automation import Automation, AutomationExecution
from app.schemas.automation import AutomationCreate, AutomationUpdate, AutomationResponse

router = APIRouter(prefix="/automations", tags=["automations"])


@router.get("/", response_model=List[AutomationResponse])
async def get_automations(db: AsyncSession = Depends(get_db)):
    """Get all automations."""
    result = await db.execute(select(Automation))
    automations = result.scalars().all()
    return [automation.to_dict() for automation in automations]


@router.get("/{automation_id}", response_model=AutomationResponse)
async def get_automation(automation_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific automation."""
    result = await db.execute(select(Automation).where(Automation.id == automation_id))
    automation = result.scalar_one_or_none()

    if not automation:
        raise HTTPException(status_code=404, detail="Automation not found")

    return automation.to_dict()


@router.post("/", response_model=AutomationResponse, status_code=201)
async def create_automation(automation: AutomationCreate, db: AsyncSession = Depends(get_db)):
    """Create a new automation."""
    from automation_engine import automation_engine

    if automation_engine:
        new_automation = await automation_engine.create_automation(automation.model_dump())
        return new_automation.to_dict()
    else:
        raise HTTPException(status_code=503, detail="Automation engine not available")


@router.put("/{automation_id}", response_model=AutomationResponse)
async def update_automation(
    automation_id: int,
    automation_update: AutomationUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an automation."""
    from automation_engine import automation_engine

    if automation_engine:
        updated = await automation_engine.update_automation(
            automation_id,
            automation_update.model_dump(exclude_unset=True)
        )

        if not updated:
            raise HTTPException(status_code=404, detail="Automation not found")

        return updated.to_dict()
    else:
        raise HTTPException(status_code=503, detail="Automation engine not available")


@router.delete("/{automation_id}", status_code=204)
async def delete_automation(automation_id: int, db: AsyncSession = Depends(get_db)):
    """Delete an automation."""
    from automation_engine import automation_engine

    if automation_engine:
        await automation_engine.delete_automation(automation_id)
        return None
    else:
        raise HTTPException(status_code=503, detail="Automation engine not available")


@router.post("/{automation_id}/trigger")
async def trigger_automation(automation_id: int, db: AsyncSession = Depends(get_db)):
    """Manually trigger an automation."""
    from automation_engine import automation_engine

    if automation_engine:
        await automation_engine.trigger_manual(automation_id)
        return {"success": True, "message": "Automation triggered"}
    else:
        raise HTTPException(status_code=503, detail="Automation engine not available")


@router.get("/{automation_id}/executions")
async def get_automation_executions(
    automation_id: int,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Get automation execution history."""
    result = await db.execute(
        select(AutomationExecution)
        .where(AutomationExecution.automation_id == automation_id)
        .order_by(AutomationExecution.created_at.desc())
        .limit(limit)
    )
    executions = result.scalars().all()

    return [execution.to_dict() for execution in executions]
