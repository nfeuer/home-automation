"""Device API routes."""
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.device import Device, DeviceType
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse, DeviceCommandRequest

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("/", response_model=List[DeviceResponse])
async def get_devices(
    device_type: str = None,
    room: str = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all devices with optional filters."""
    query = select(Device)

    if device_type:
        query = query.where(Device.device_type == device_type)

    if room:
        query = query.where(Device.room == room)

    result = await db.execute(query)
    devices = result.scalars().all()

    return [device.to_dict() for device in devices]


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific device."""
    result = await db.execute(select(Device).where(Device.device_id == device_id))
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return device.to_dict()


@router.post("/", response_model=DeviceResponse, status_code=201)
async def create_device(device: DeviceCreate, db: AsyncSession = Depends(get_db)):
    """Register a new device."""
    from device_manager import device_manager

    # Check if device already exists
    result = await db.execute(select(Device).where(Device.device_id == device.device_id))
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=400, detail="Device already exists")

    # Register device
    new_device = await device_manager.register_device(
        device_id=device.device_id,
        name=device.name,
        device_type=device.device_type,
        protocol=device.protocol,
        room=device.room,
        zone=device.zone,
        capabilities=device.capabilities,
        attributes=device.attributes,
        connection_info=device.connection_info
    )

    return new_device.to_dict()


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: str,
    device_update: DeviceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a device."""
    result = await db.execute(select(Device).where(Device.device_id == device_id))
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    # Update fields
    update_data = device_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(device, field, value)

    await db.commit()
    await db.refresh(device)

    return device.to_dict()


@router.delete("/{device_id}", status_code=204)
async def delete_device(device_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a device."""
    from device_manager import device_manager

    await device_manager.unregister_device(device_id)
    return None


@router.post("/{device_id}/command")
async def send_command(
    device_id: str,
    command_request: DeviceCommandRequest,
    db: AsyncSession = Depends(get_db)
):
    """Send a command to a device."""
    from device_manager import device_manager

    result = await device_manager.send_command(
        device_id,
        command_request.command,
        command_request.parameters
    )

    if not result:
        raise HTTPException(status_code=400, detail="Failed to send command")

    return {"success": True, "message": "Command sent"}


@router.get("/{device_id}/state")
async def get_device_state(device_id: str, db: AsyncSession = Depends(get_db)):
    """Get device state."""
    result = await db.execute(select(Device).where(Device.device_id == device_id))
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return {"device_id": device_id, "state": device.state, "online": device.online}
