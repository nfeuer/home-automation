"""Device Manager for device discovery and control."""
import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.device import Device, DeviceType, DeviceProtocol
from app.models.event import Event
from app.database import async_session_maker
from app.config import settings, config

logger = logging.getLogger(__name__)


class DeviceManager:
    """Manages device discovery, registration, and control."""

    def __init__(self):
        self.devices: Dict[str, Device] = {}
        self.matter_controller = None
        self.discovery_running = False

    async def initialize(self):
        """Initialize device manager."""
        logger.info("Initializing Device Manager")

        # Load devices from database
        await self.load_devices()

        # Initialize Matter controller if enabled
        if settings.MATTER_ENABLED:
            try:
                await self.initialize_matter()
            except Exception as e:
                logger.error(f"Failed to initialize Matter controller: {e}")

        logger.info(f"Device Manager initialized with {len(self.devices)} devices")

    async def load_devices(self):
        """Load devices from database."""
        async with async_session_maker() as session:
            result = await session.execute(select(Device))
            devices = result.scalars().all()

            for device in devices:
                self.devices[device.device_id] = device

            logger.info(f"Loaded {len(devices)} devices from database")

    async def initialize_matter(self):
        """Initialize Matter controller."""
        try:
            # Note: Matter support requires python-matter-server
            # This is a simplified initialization
            logger.info("Matter support enabled - initializing controller")

            # In production, you would:
            # from matter_server.client import Client
            # self.matter_controller = Client(...)
            # await self.matter_controller.connect()

            logger.warning("Matter controller initialization is a stub - requires python-matter-server setup")

        except Exception as e:
            logger.error(f"Error initializing Matter controller: {e}")

    async def start_discovery(self):
        """Start device discovery."""
        if self.discovery_running:
            logger.warning("Discovery already running")
            return

        self.discovery_running = True
        logger.info("Starting device discovery")

        # Start discovery tasks
        tasks = []

        if config.get('devices.discovery.protocols'):
            protocols = config.get('devices.discovery.protocols', [])

            if 'matter' in protocols and settings.MATTER_ENABLED:
                tasks.append(self.discover_matter_devices())

            if 'mdns' in protocols:
                tasks.append(self.discover_mdns_devices())

            if 'upnp' in protocols:
                tasks.append(self.discover_upnp_devices())

        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def stop_discovery(self):
        """Stop device discovery."""
        self.discovery_running = False
        logger.info("Stopping device discovery")

    async def discover_matter_devices(self):
        """Discover Matter devices."""
        logger.info("Discovering Matter devices...")

        try:
            # In production with python-matter-server:
            # if self.matter_controller:
            #     nodes = await self.matter_controller.get_nodes()
            #     for node in nodes:
            #         await self.register_matter_device(node)

            logger.info("Matter device discovery is a stub - requires python-matter-server")

        except Exception as e:
            logger.error(f"Error discovering Matter devices: {e}")

    async def discover_mdns_devices(self):
        """Discover devices via mDNS/Zeroconf."""
        logger.info("Discovering mDNS devices...")

        try:
            from zeroconf import ServiceBrowser, ServiceListener, Zeroconf

            class DeviceListener(ServiceListener):
                def __init__(self, manager):
                    self.manager = manager

                def add_service(self, zc, type_, name):
                    info = zc.get_service_info(type_, name)
                    if info:
                        logger.info(f"Discovered mDNS device: {name}")
                        # Process device info
                        asyncio.create_task(self.manager.process_mdns_device(info))

                def remove_service(self, zc, type_, name):
                    logger.debug(f"mDNS device removed: {name}")

                def update_service(self, zc, type_, name):
                    pass

            zeroconf = Zeroconf()
            # Common service types for smart home devices
            services = ["_matter._tcp.local.", "_hap._tcp.local.", "_http._tcp.local."]

            browsers = [ServiceBrowser(zeroconf, service, DeviceListener(self)) for service in services]

            # Run for a limited time
            await asyncio.sleep(30)

            zeroconf.close()
            logger.info("mDNS discovery completed")

        except Exception as e:
            logger.error(f"Error discovering mDNS devices: {e}")

    async def discover_upnp_devices(self):
        """Discover UPnP devices."""
        logger.info("Discovering UPnP devices...")

        try:
            from ssdpy import SSDPClient

            client = SSDPClient()
            devices = client.m_search("ssdp:all", timeout=5)

            for device in devices:
                logger.info(f"Discovered UPnP device: {device.get('location')}")
                await self.process_upnp_device(device)

        except Exception as e:
            logger.error(f"Error discovering UPnP devices: {e}")

    async def process_mdns_device(self, info):
        """Process discovered mDNS device."""
        # Extract device information and register
        pass

    async def process_upnp_device(self, device_info):
        """Process discovered UPnP device."""
        # Extract device information and register
        pass

    async def register_device(
        self,
        device_id: str,
        name: str,
        device_type: DeviceType,
        protocol: DeviceProtocol,
        **kwargs
    ) -> Device:
        """Register a new device."""
        async with async_session_maker() as session:
            # Check if device already exists
            result = await session.execute(
                select(Device).where(Device.device_id == device_id)
            )
            existing_device = result.scalar_one_or_none()

            if existing_device:
                logger.info(f"Device {device_id} already registered")
                return existing_device

            # Create new device
            device = Device(
                device_id=device_id,
                name=name,
                device_type=device_type,
                protocol=protocol,
                online=True,
                last_seen=datetime.utcnow().isoformat(),
                **kwargs
            )

            session.add(device)
            await session.commit()
            await session.refresh(device)

            self.devices[device_id] = device

            # Log event
            await self.log_event(
                event_type="device_registered",
                device_id=device_id,
                message=f"Device {name} registered",
                data=device.to_dict()
            )

            logger.info(f"Registered device: {name} ({device_id})")
            return device

    async def unregister_device(self, device_id: str):
        """Unregister a device."""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Device).where(Device.device_id == device_id)
            )
            device = result.scalar_one_or_none()

            if device:
                await session.delete(device)
                await session.commit()

                if device_id in self.devices:
                    del self.devices[device_id]

                logger.info(f"Unregistered device: {device_id}")

    async def update_device_state(self, device_id: str, state: Dict[str, Any]):
        """Update device state."""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Device).where(Device.device_id == device_id)
            )
            device = result.scalar_one_or_none()

            if device:
                device.state = {**device.state, **state}
                device.last_seen = datetime.utcnow().isoformat()
                device.online = True

                await session.commit()
                await session.refresh(device)

                self.devices[device_id] = device

                # Log state change event
                await self.log_event(
                    event_type="device_state_changed",
                    device_id=device_id,
                    message=f"Device state updated",
                    data={"state": state}
                )

                return device
            else:
                logger.warning(f"Device {device_id} not found")
                return None

    async def send_command(self, device_id: str, command: str, parameters: Dict[str, Any] = None):
        """Send command to device."""
        device = self.devices.get(device_id)

        if not device:
            logger.error(f"Device {device_id} not found")
            return False

        if not device.online:
            logger.warning(f"Device {device_id} is offline")
            return False

        try:
            logger.info(f"Sending command to {device_id}: {command}")

            # Route command based on protocol
            if device.protocol == DeviceProtocol.MQTT:
                return await self.send_mqtt_command(device, command, parameters)
            elif device.protocol == DeviceProtocol.MATTER:
                return await self.send_matter_command(device, command, parameters)
            else:
                logger.warning(f"Unsupported protocol: {device.protocol}")
                return False

        except Exception as e:
            logger.error(f"Error sending command to {device_id}: {e}")
            return False

    async def send_mqtt_command(self, device: Device, command: str, parameters: Dict[str, Any]):
        """Send MQTT command to device."""
        from mqtt_handler import mqtt_handler

        command_data = {
            "command": command,
            "parameters": parameters or {},
            "timestamp": datetime.utcnow().isoformat()
        }

        return mqtt_handler.publish_device_command(device.device_id, command_data)

    async def send_matter_command(self, device: Device, command: str, parameters: Dict[str, Any]):
        """Send Matter command to device."""
        # In production with python-matter-server:
        # if self.matter_controller and device.matter_node_id:
        #     await self.matter_controller.send_command(...)

        logger.warning("Matter command sending is a stub - requires python-matter-server")
        return False

    async def get_device(self, device_id: str) -> Optional[Device]:
        """Get device by ID."""
        return self.devices.get(device_id)

    async def get_all_devices(self) -> List[Device]:
        """Get all devices."""
        return list(self.devices.values())

    async def get_devices_by_type(self, device_type: DeviceType) -> List[Device]:
        """Get devices by type."""
        return [d for d in self.devices.values() if d.device_type == device_type]

    async def get_devices_by_room(self, room: str) -> List[Device]:
        """Get devices by room."""
        return [d for d in self.devices.values() if d.room == room]

    async def log_event(self, event_type: str, message: str, device_id: str = None, data: Dict = None):
        """Log an event."""
        async with async_session_maker() as session:
            event = Event(
                event_type=event_type,
                device_id=device_id,
                message=message,
                data=data or {},
                severity="info"
            )

            session.add(event)
            await session.commit()


# Global device manager instance
device_manager = DeviceManager()
