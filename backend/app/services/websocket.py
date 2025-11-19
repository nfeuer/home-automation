"""WebSocket manager for real-time updates."""
import asyncio
import json
import logging
from typing import Dict, Set, Any
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages WebSocket connections and broadcasts."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.subscriptions: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

        # Send initial connection message
        await self.send_personal_message(websocket, {
            "type": "connection",
            "status": "connected",
            "timestamp": datetime.utcnow().isoformat()
        })

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.discard(websocket)

        # Remove from all subscriptions
        for topic_sockets in self.subscriptions.values():
            topic_sockets.discard(websocket)

        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send a message to a specific WebSocket."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            self.disconnect(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast a message to all connected WebSockets."""
        disconnected = set()

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {e}")
                disconnected.add(connection)

        # Clean up disconnected sockets
        for connection in disconnected:
            self.disconnect(connection)

    async def broadcast_to_topic(self, topic: str, message: Dict[str, Any]):
        """Broadcast a message to all WebSockets subscribed to a topic."""
        if topic not in self.subscriptions:
            return

        disconnected = set()

        for connection in self.subscriptions[topic]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to topic {topic}: {e}")
                disconnected.add(connection)

        # Clean up disconnected sockets
        for connection in disconnected:
            self.disconnect(connection)

    def subscribe(self, websocket: WebSocket, topic: str):
        """Subscribe a WebSocket to a topic."""
        if topic not in self.subscriptions:
            self.subscriptions[topic] = set()

        self.subscriptions[topic].add(websocket)
        logger.debug(f"WebSocket subscribed to topic: {topic}")

    def unsubscribe(self, websocket: WebSocket, topic: str):
        """Unsubscribe a WebSocket from a topic."""
        if topic in self.subscriptions:
            self.subscriptions[topic].discard(websocket)
            logger.debug(f"WebSocket unsubscribed from topic: {topic}")

    async def handle_message(self, websocket: WebSocket, message: Dict[str, Any]):
        """Handle incoming WebSocket messages."""
        message_type = message.get("type")

        if message_type == "subscribe":
            topic = message.get("topic")
            if topic:
                self.subscribe(websocket, topic)
                await self.send_personal_message(websocket, {
                    "type": "subscribed",
                    "topic": topic,
                    "timestamp": datetime.utcnow().isoformat()
                })

        elif message_type == "unsubscribe":
            topic = message.get("topic")
            if topic:
                self.unsubscribe(websocket, topic)
                await self.send_personal_message(websocket, {
                    "type": "unsubscribed",
                    "topic": topic,
                    "timestamp": datetime.utcnow().isoformat()
                })

        elif message_type == "ping":
            await self.send_personal_message(websocket, {
                "type": "pong",
                "timestamp": datetime.utcnow().isoformat()
            })

    async def notify_device_update(self, device_id: str, data: Dict[str, Any]):
        """Notify clients about device updates."""
        message = {
            "type": "device_update",
            "device_id": device_id,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.broadcast_to_topic(f"device:{device_id}", message)
        await self.broadcast_to_topic("devices", message)

    async def notify_automation_execution(self, automation_id: int, execution_data: Dict[str, Any]):
        """Notify clients about automation execution."""
        message = {
            "type": "automation_execution",
            "automation_id": automation_id,
            "data": execution_data,
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.broadcast_to_topic(f"automation:{automation_id}", message)
        await self.broadcast_to_topic("automations", message)

    async def notify_event(self, event_data: Dict[str, Any]):
        """Notify clients about new events."""
        message = {
            "type": "event",
            "data": event_data,
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.broadcast_to_topic("events", message)


# Global WebSocket manager instance
ws_manager = WebSocketManager()
