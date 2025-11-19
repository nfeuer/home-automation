"""MQTT Handler for device communication."""
import asyncio
import json
import logging
from typing import Optional, Callable, Dict, Any
from datetime import datetime
import paho.mqtt.client as mqtt
from app.config import settings, config

logger = logging.getLogger(__name__)


class MQTTHandler:
    """MQTT handler for device communication."""

    def __init__(self):
        self.client: Optional[mqtt.Client] = None
        self.connected = False
        self.message_callbacks: Dict[str, list] = {}
        self.loop = None

    async def connect(self):
        """Connect to MQTT broker."""
        try:
            self.client = mqtt.Client(
                client_id=settings.MQTT_CLIENT_ID,
                protocol=mqtt.MQTTv311
            )

            # Set callbacks
            self.client.on_connect = self._on_connect
            self.client.on_disconnect = self._on_disconnect
            self.client.on_message = self._on_message

            # Set credentials if provided
            if settings.MQTT_USERNAME and settings.MQTT_PASSWORD:
                self.client.username_pw_set(
                    settings.MQTT_USERNAME,
                    settings.MQTT_PASSWORD
                )

            # Connect
            logger.info(f"Connecting to MQTT broker at {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}")
            self.client.connect(
                settings.MQTT_BROKER_HOST,
                settings.MQTT_BROKER_PORT,
                keepalive=60
            )

            # Start loop in background
            self.client.loop_start()

            # Wait for connection
            for _ in range(50):
                if self.connected:
                    break
                await asyncio.sleep(0.1)

            if not self.connected:
                logger.error("Failed to connect to MQTT broker")
                return False

            logger.info("Connected to MQTT broker successfully")
            return True

        except Exception as e:
            logger.error(f"Error connecting to MQTT broker: {e}")
            return False

    def disconnect(self):
        """Disconnect from MQTT broker."""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            self.connected = False
            logger.info("Disconnected from MQTT broker")

    def _on_connect(self, client, userdata, flags, rc):
        """Callback for when connected to MQTT broker."""
        if rc == 0:
            self.connected = True
            logger.info("MQTT connection established")

            # Subscribe to device topics
            device_state_topic = config.get('mqtt.topics.device_state', 'home/devices/+/state')
            automation_topic = config.get('mqtt.topics.automation', 'home/automation/#')
            system_topic = config.get('mqtt.topics.system', 'home/system/#')

            self.client.subscribe(device_state_topic)
            self.client.subscribe(automation_topic)
            self.client.subscribe(system_topic)

            logger.info(f"Subscribed to topics: {device_state_topic}, {automation_topic}, {system_topic}")
        else:
            logger.error(f"MQTT connection failed with code {rc}")

    def _on_disconnect(self, client, userdata, rc):
        """Callback for when disconnected from MQTT broker."""
        self.connected = False
        if rc != 0:
            logger.warning(f"Unexpected MQTT disconnection (code: {rc}). Reconnecting...")
        else:
            logger.info("MQTT disconnected")

    def _on_message(self, client, userdata, msg):
        """Callback for when a message is received."""
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8')

            logger.debug(f"MQTT message received: {topic} = {payload}")

            # Try to parse as JSON
            try:
                data = json.loads(payload)
            except json.JSONDecodeError:
                data = {"value": payload}

            # Call registered callbacks
            self._trigger_callbacks(topic, data)

        except Exception as e:
            logger.error(f"Error processing MQTT message: {e}")

    def _trigger_callbacks(self, topic: str, data: Any):
        """Trigger callbacks for a topic."""
        # Check exact match
        if topic in self.message_callbacks:
            for callback in self.message_callbacks[topic]:
                try:
                    callback(topic, data)
                except Exception as e:
                    logger.error(f"Error in MQTT callback: {e}")

        # Check wildcard matches
        for pattern, callbacks in self.message_callbacks.items():
            if self._topic_matches(topic, pattern):
                for callback in callbacks:
                    try:
                        callback(topic, data)
                    except Exception as e:
                        logger.error(f"Error in MQTT callback: {e}")

    def _topic_matches(self, topic: str, pattern: str) -> bool:
        """Check if topic matches pattern with wildcards."""
        topic_parts = topic.split('/')
        pattern_parts = pattern.split('/')

        if len(topic_parts) != len(pattern_parts) and '#' not in pattern:
            return False

        for i, pattern_part in enumerate(pattern_parts):
            if pattern_part == '#':
                return True
            if pattern_part == '+':
                continue
            if i >= len(topic_parts) or topic_parts[i] != pattern_part:
                return False

        return True

    def subscribe(self, topic: str, callback: Callable):
        """Subscribe to a topic with callback."""
        if topic not in self.message_callbacks:
            self.message_callbacks[topic] = []

        self.message_callbacks[topic].append(callback)

        if self.client and self.connected:
            self.client.subscribe(topic)
            logger.info(f"Subscribed to MQTT topic: {topic}")

    def unsubscribe(self, topic: str, callback: Optional[Callable] = None):
        """Unsubscribe from a topic."""
        if topic in self.message_callbacks:
            if callback:
                self.message_callbacks[topic].remove(callback)
                if not self.message_callbacks[topic]:
                    del self.message_callbacks[topic]
                    if self.client:
                        self.client.unsubscribe(topic)
            else:
                del self.message_callbacks[topic]
                if self.client:
                    self.client.unsubscribe(topic)

            logger.info(f"Unsubscribed from MQTT topic: {topic}")

    def publish(self, topic: str, payload: Any, retain: bool = False):
        """Publish message to topic."""
        if not self.connected:
            logger.warning("Cannot publish: MQTT not connected")
            return False

        try:
            # Convert payload to JSON if it's a dict
            if isinstance(payload, dict):
                payload = json.dumps(payload)

            self.client.publish(topic, payload, retain=retain)
            logger.debug(f"Published to {topic}: {payload}")
            return True

        except Exception as e:
            logger.error(f"Error publishing MQTT message: {e}")
            return False

    def publish_device_state(self, device_id: str, state: Dict[str, Any]):
        """Publish device state update."""
        topic = f"home/devices/{device_id}/state"
        state_with_timestamp = {
            **state,
            "timestamp": datetime.utcnow().isoformat()
        }
        return self.publish(topic, state_with_timestamp, retain=True)

    def publish_device_command(self, device_id: str, command: Dict[str, Any]):
        """Publish device command."""
        topic = f"home/devices/{device_id}/command"
        command_with_timestamp = {
            **command,
            "timestamp": datetime.utcnow().isoformat()
        }
        return self.publish(topic, command_with_timestamp)


# Global MQTT handler instance
mqtt_handler = MQTTHandler()
