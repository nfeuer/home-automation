# Device Integration Guide

This guide explains how to integrate various types of devices with the Home Automation Hub.

## Table of Contents

- [MQTT Devices](#mqtt-devices)
- [Matter Devices](#matter-devices)
- [Zigbee Devices](#zigbee-devices)
- [Z-Wave Devices](#z-wave-devices)
- [HTTP/REST API Devices](#httprest-api-devices)
- [Custom Device Integration](#custom-device-integration)

---

## MQTT Devices

MQTT is a lightweight messaging protocol perfect for IoT devices.

### Setup MQTT Broker

1. **Install Mosquitto** (if not using Docker):
```bash
sudo apt install mosquitto mosquitto-clients
```

2. **Configure in .env**:
```env
MQTT_BROKER_HOST=localhost
MQTT_BROKER_PORT=1883
MQTT_USERNAME=
MQTT_PASSWORD=
```

### Topic Structure

The hub uses the following MQTT topic structure:

- **Device State**: `home/devices/{device_id}/state`
- **Device Command**: `home/devices/{device_id}/command`
- **Automation**: `home/automation/#`
- **System**: `home/system/#`

### Publishing Device State

Devices should publish their state to their state topic:

```bash
mosquitto_pub -h localhost -t "home/devices/light-001/state" -m '{
  "power": "on",
  "brightness": 75,
  "color": "#FF5733",
  "timestamp": "2024-01-01T12:00:00Z"
}'
```

### Receiving Commands

Devices should subscribe to their command topic:

```bash
mosquitto_sub -h localhost -t "home/devices/light-001/command"
```

Command format:
```json
{
  "command": "turn_on",
  "parameters": {
    "brightness": 50
  },
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### Example: ESP8266/ESP32 Device

```cpp
#include <ESP8266WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

const char* mqtt_server = "192.168.1.100";
const char* device_id = "light-001";

WiFiClient espClient;
PubSubClient client(espClient);

void setup() {
  client.setServer(mqtt_server, 1883);
  client.setCallback(callback);
}

void callback(char* topic, byte* payload, unsigned int length) {
  StaticJsonDocument<256> doc;
  deserializeJson(doc, payload, length);

  String command = doc["command"];

  if (command == "turn_on") {
    int brightness = doc["parameters"]["brightness"] | 100;
    turnOnLight(brightness);
  } else if (command == "turn_off") {
    turnOffLight();
  }

  publishState();
}

void publishState() {
  StaticJsonDocument<256> doc;
  doc["power"] = lightState ? "on" : "off";
  doc["brightness"] = currentBrightness;

  char buffer[256];
  serializeJson(doc, buffer);

  String topic = "home/devices/" + String(device_id) + "/state";
  client.publish(topic.c_str(), buffer);
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();
}
```

### Registering MQTT Device

Register the device via API:

```bash
curl -X POST http://localhost:8000/api/devices \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "light-001",
    "name": "Living Room Light",
    "device_type": "light",
    "protocol": "mqtt",
    "room": "living_room",
    "capabilities": ["power", "brightness", "color"],
    "attributes": {
      "manufacturer": "Custom",
      "model": "ESP8266 LED"
    },
    "connection_info": {
      "mqtt_topic": "home/devices/light-001"
    }
  }'
```

---

## Matter Devices

Matter (formerly Project CHIP) is a unified smart home standard.

### Prerequisites

1. **Enable Matter** in `.env`:
```env
MATTER_ENABLED=true
MATTER_VENDOR_ID=0xFFF1
MATTER_PRODUCT_ID=0x8000
```

2. **Install Matter dependencies**:
```bash
pip install python-matter-server chip-clusters
```

### Commissioning Devices

1. **Put device in pairing mode** (refer to device manual)

2. **Use commissioning code or QR code**:
   - Manual pairing code: 11-digit code from device
   - QR code: Scan with Matter-compatible app

3. **Automatic discovery**: The hub will automatically discover Matter devices on your network

### Matter Device Types Supported

- Lights (On/Off, Dimmable, Color)
- Switches
- Sensors (Temperature, Humidity, Occupancy, Contact)
- Locks
- Thermostats
- Plugs
- Window Coverings

### Example: Matter Light Bulb

Matter devices are automatically registered when commissioned. The hub handles:

- Device discovery
- State synchronization
- Command translation
- Attribute updates

### Testing Matter Connection

Check Matter controller status:

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "mqtt_connected": true,
  "devices_count": 5,
  "matter_enabled": true
}
```

---

## Zigbee Devices

Zigbee devices require a Zigbee coordinator/gateway.

### Setup Zigbee Bridge

1. **Using Zigbee2MQTT**:

Install Zigbee2MQTT alongside the hub:

```bash
# Install Zigbee2MQTT
sudo docker run -d \
  --name zigbee2mqtt \
  --device=/dev/ttyUSB0 \
  -v $(pwd)/zigbee2mqtt-data:/app/data \
  -e TZ=America/New_York \
  koenkk/zigbee2mqtt
```

2. **Configure MQTT bridge**:

Zigbee2MQTT publishes to MQTT topics, which the hub can subscribe to:

```yaml
# zigbee2mqtt configuration
mqtt:
  base_topic: zigbee2mqtt
  server: mqtt://localhost:1883
```

3. **Map Zigbee devices**:

Devices appear as MQTT devices with topics like:
- `zigbee2mqtt/{friendly_name}/state`
- `zigbee2mqtt/{friendly_name}/set`

### Pairing Zigbee Devices

1. Enable pairing in Zigbee2MQTT:
```bash
mosquitto_pub -h localhost -t "zigbee2mqtt/bridge/request/permit_join" -m '{"value": true}'
```

2. Put device in pairing mode (usually by pressing a button)

3. Device will auto-register via MQTT integration

---

## Z-Wave Devices

Z-Wave devices require a Z-Wave controller/gateway.

### Setup Z-Wave Bridge

1. **Using Z-Wave JS UI**:

```bash
docker run -d \
  --name zwave-js-ui \
  --device=/dev/ttyACM0 \
  -v $(pwd)/zwave-config:/usr/src/app/store \
  -p 8091:8091 \
  -p 3001:3000 \
  zwavejs/zwave-js-ui:latest
```

2. **Configure MQTT in Z-Wave JS UI**:
   - Enable MQTT Gateway
   - Set MQTT broker to `mqtt://localhost:1883`
   - Set base topic to `zwave`

3. **Devices publish to**:
   - State: `zwave/{node_id}/{endpoint}/{class}/{property}`
   - Command: `zwave/{node_id}/{endpoint}/{class}/{property}/set`

### Pairing Z-Wave Devices

1. Access Z-Wave JS UI at http://localhost:8091
2. Click "Start Inclusion"
3. Activate pairing on device
4. Device auto-registers via MQTT

---

## HTTP/REST API Devices

Many devices expose HTTP/REST APIs for control.

### Integration Methods

#### 1. Direct HTTP Commands

Configure device with HTTP protocol:

```json
{
  "device_id": "tv-001",
  "name": "Living Room TV",
  "device_type": "media_player",
  "protocol": "http",
  "connection_info": {
    "base_url": "http://192.168.1.50:8080",
    "auth_type": "basic",
    "username": "admin",
    "password": "password"
  }
}
```

#### 2. Automation Webhook Actions

Use webhook actions in automations:

```json
{
  "type": "webhook",
  "url": "http://192.168.1.50:8080/api/power",
  "method": "POST",
  "headers": {
    "Authorization": "Bearer token123"
  },
  "data": {
    "power": "on"
  }
}
```

### Example: Philips Hue Bridge

```bash
# Register Hue bridge
curl -X POST http://localhost:8000/api/devices \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "hue-bridge-001",
    "name": "Hue Bridge",
    "device_type": "hub",
    "protocol": "http",
    "connection_info": {
      "base_url": "http://192.168.1.100",
      "api_key": "your-hue-api-key"
    }
  }'

# Control Hue light via webhook
{
  "type": "webhook",
  "url": "http://192.168.1.100/api/your-api-key/lights/1/state",
  "method": "PUT",
  "data": {
    "on": true,
    "bri": 254
  }
}
```

---

## Custom Device Integration

Create custom device integrations using the API.

### Python Example

```python
import asyncio
import httpx

class CustomDevice:
    def __init__(self, hub_url, device_config):
        self.hub_url = hub_url
        self.device_config = device_config
        self.device_id = device_config['device_id']

    async def register(self):
        """Register device with hub."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.hub_url}/api/devices",
                json=self.device_config
            )
            return response.json()

    async def update_state(self, state):
        """Update device state."""
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.hub_url}/api/devices/{self.device_id}",
                json={"state": state}
            )
            return response.json()

    async def poll_state(self):
        """Poll device state periodically."""
        while True:
            # Get state from your device
            state = self.read_device_state()

            # Update hub
            await self.update_state(state)

            # Wait before next poll
            await asyncio.sleep(30)

    def read_device_state(self):
        """Implement device-specific state reading."""
        # Your custom logic here
        return {
            "power": "on",
            "temperature": 22.5
        }

# Usage
device = CustomDevice(
    hub_url="http://localhost:8000",
    device_config={
        "device_id": "custom-001",
        "name": "Custom Sensor",
        "device_type": "sensor",
        "protocol": "http",
        "capabilities": ["temperature", "humidity"]
    }
)

asyncio.run(device.register())
asyncio.run(device.poll_state())
```

### Node.js Example

```javascript
const axios = require('axios');

class CustomDevice {
  constructor(hubUrl, deviceConfig) {
    this.hubUrl = hubUrl;
    this.deviceConfig = deviceConfig;
    this.deviceId = deviceConfig.device_id;
  }

  async register() {
    const response = await axios.post(
      `${this.hubUrl}/api/devices`,
      this.deviceConfig
    );
    return response.data;
  }

  async updateState(state) {
    const response = await axios.put(
      `${this.hubUrl}/api/devices/${this.deviceId}`,
      { state }
    );
    return response.data;
  }

  async pollState() {
    setInterval(async () => {
      const state = await this.readDeviceState();
      await this.updateState(state);
    }, 30000);
  }

  async readDeviceState() {
    // Your device-specific logic
    return {
      power: 'on',
      value: 42
    };
  }
}

// Usage
const device = new CustomDevice('http://localhost:8000', {
  device_id: 'custom-001',
  name: 'Custom Device',
  device_type: 'sensor',
  protocol: 'http',
  capabilities: ['value']
});

device.register().then(() => {
  device.pollState();
});
```

---

## Troubleshooting

### Device Not Discovered

1. **Check network connectivity**
2. **Verify protocol is enabled** in config
3. **Check device is in pairing mode**
4. **Review logs**: `tail -f logs/home-automation.log`

### MQTT Connection Issues

```bash
# Test MQTT broker
mosquitto_sub -h localhost -t "#" -v

# Test device publishing
mosquitto_pub -h localhost -t "home/test" -m "Hello"
```

### Matter Pairing Issues

1. **Reset Matter device** (refer to device manual)
2. **Check network**: Matter requires IPv6
3. **Verify commissioner**: Check Matter controller logs
4. **Try re-commissioning**: Reset and pair again

### Device State Not Updating

1. **Check device is online**
2. **Verify MQTT topics** are correct
3. **Check WebSocket connection** in browser console
4. **Review automation logs** for errors

---

## Best Practices

### Device Naming

- Use descriptive names: "Living Room Light" not "Light 1"
- Include location: "Bedroom Temperature Sensor"
- Be consistent with naming conventions

### Device Organization

- **Group by room**: Organize devices by physical location
- **Use zones**: Create logical zones (upstairs, downstairs, outdoor)
- **Tag devices**: Use tags for easy filtering

### State Management

- **Report all state changes**: Update hub when device state changes
- **Include timestamps**: Add timestamps to state updates
- **Handle offline gracefully**: Implement reconnection logic

### Security

- **Use authentication**: Enable MQTT authentication
- **Encrypt connections**: Use TLS/SSL for MQTT
- **Segment network**: Use VLANs for IoT devices
- **Regular updates**: Keep device firmware updated

---

## Resources

- [MQTT Documentation](https://mqtt.org/)
- [Matter Specification](https://csa-iot.org/all-solutions/matter/)
- [Zigbee2MQTT](https://www.zigbee2mqtt.io/)
- [Z-Wave JS](https://zwave-js.github.io/node-zwave-js/)
- [Home Automation Hub API Docs](API.md)
