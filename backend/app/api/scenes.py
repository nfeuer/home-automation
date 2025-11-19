"""Scene API routes."""
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.scene import Scene
from app.schemas.scene import SceneCreate, SceneUpdate, SceneResponse

router = APIRouter(prefix="/scenes", tags=["scenes"])


@router.get("/", response_model=List[SceneResponse])
async def get_scenes(db: AsyncSession = Depends(get_db)):
    """Get all scenes."""
    result = await db.execute(select(Scene))
    scenes = result.scalars().all()
    return [scene.to_dict() for scene in scenes]


@router.get("/{scene_id}", response_model=SceneResponse)
async def get_scene(scene_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific scene."""
    result = await db.execute(select(Scene).where(Scene.id == scene_id))
    scene = result.scalar_one_or_none()

    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    return scene.to_dict()


@router.post("/", response_model=SceneResponse, status_code=201)
async def create_scene(scene: SceneCreate, db: AsyncSession = Depends(get_db)):
    """Create a new scene."""
    new_scene = Scene(**scene.model_dump())
    db.add(new_scene)
    await db.commit()
    await db.refresh(new_scene)

    return new_scene.to_dict()


@router.put("/{scene_id}", response_model=SceneResponse)
async def update_scene(
    scene_id: int,
    scene_update: SceneUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a scene."""
    result = await db.execute(select(Scene).where(Scene.id == scene_id))
    scene = result.scalar_one_or_none()

    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    update_data = scene_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(scene, field, value)

    await db.commit()
    await db.refresh(scene)

    return scene.to_dict()


@router.delete("/{scene_id}", status_code=204)
async def delete_scene(scene_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a scene."""
    result = await db.execute(select(Scene).where(Scene.id == scene_id))
    scene = result.scalar_one_or_none()

    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    await db.delete(scene)
    await db.commit()

    return None


@router.post("/{scene_id}/activate")
async def activate_scene(scene_id: int, db: AsyncSession = Depends(get_db)):
    """Activate a scene (apply device states)."""
    from device_manager import device_manager

    result = await db.execute(select(Scene).where(Scene.id == scene_id))
    scene = result.scalar_one_or_none()

    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    if not scene.enabled:
        raise HTTPException(status_code=400, detail="Scene is disabled")

    # Apply each device state
    results = []
    for device_state in scene.device_states:
        device_id = device_state.get('device_id')
        state = device_state.get('state', {})

        if device_id and state:
            # Send command to set state
            for key, value in state.items():
                success = await device_manager.send_command(
                    device_id,
                    f"set_{key}",
                    {"value": value}
                )
                results.append({"device_id": device_id, "key": key, "success": success})

    return {"success": True, "results": results}
