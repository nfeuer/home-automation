# Home Automation Hub - API Documentation

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently, the API does not require authentication. This can be enabled by setting `API_KEY_ENABLED=true` in the environment configuration.

## Endpoints

### Health Check

#### GET /health
Get system health status.

**Response:**
```json
{
  "status": "healthy",
  "mqtt_connected": true,
  "devices_count": 10
}
```

---

## Devices

### GET /api/devices
Get all devices with optional filters.

**Query Parameters:**
- `device_type` (optional): Filter by device type
- `room` (optional): Filter by room

**Response:**
```json
[
  {
    "id": 1,
    "device_id": "light-001",
    "name": "Living Room Light",
    "device_type": "light",
    "protocol": "mqtt",
    "room": "living_room",
    "online": true,
    "enabled": true,
    "state": {
      "power": "on",
      "brightness": 75
    },
    "capabilities": ["power", "brightness"],
    "attributes": {},
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

### GET /api/devices/{device_id}
Get a specific device.

**Response:** Same as single device object above.

### POST /api/devices
Register a new device.

**Request Body:**
```json
{
  "device_id": "light-001",
  "name": "Living Room Light",
  "device_type": "light",
  "protocol": "mqtt",
  "room": "living_room",
  "capabilities": ["power", "brightness"],
  "attributes": {
    "manufacturer": "Philips",
    "model": "Hue White"
  },
  "connection_info": {
    "mqtt_topic": "home/lights/living-room"
  }
}
```

**Response:** Created device object.

### PUT /api/devices/{device_id}
Update a device.

**Request Body:**
```json
{
  "name": "Updated Name",
  "room": "bedroom",
  "enabled": true
}
```

**Response:** Updated device object.

### DELETE /api/devices/{device_id}
Delete a device.

**Response:** 204 No Content

### POST /api/devices/{device_id}/command
Send a command to a device.

**Request Body:**
```json
{
  "command": "turn_on",
  "parameters": {
    "brightness": 50
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Command sent"
}
```

### GET /api/devices/{device_id}/state
Get device state.

**Response:**
```json
{
  "device_id": "light-001",
  "state": {
    "power": "on",
    "brightness": 75
  },
  "online": true
}
```

---

## Automations

### GET /api/automations
Get all automations.

**Response:**
```json
[
  {
    "id": 1,
    "name": "Morning Routine",
    "description": "Turn on lights at sunrise",
    "enabled": true,
    "triggers": [
      {
        "type": "time",
        "cron": "0 6 * * *"
      }
    ],
    "conditions": [
      {
        "type": "time",
        "weekday": ["monday", "tuesday", "wednesday", "thursday", "friday"]
      }
    ],
    "actions": [
      {
        "type": "device_control",
        "device_id": "light-001",
        "command": "turn_on",
        "parameters": {"brightness": 50}
      }
    ],
    "mode": "single",
    "tags": ["morning", "lights"],
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### GET /api/automations/{id}
Get a specific automation.

### POST /api/automations
Create a new automation.

**Request Body:**
```json
{
  "name": "Evening Lights",
  "description": "Turn on lights at sunset",
  "enabled": true,
  "triggers": [
    {
      "type": "time",
      "at": "18:00"
    }
  ],
  "conditions": [],
  "actions": [
    {
      "type": "device_control",
      "device_id": "light-001",
      "command": "turn_on"
    }
  ],
  "mode": "single",
  "tags": ["evening"]
}
```

### PUT /api/automations/{id}
Update an automation.

### DELETE /api/automations/{id}
Delete an automation.

### POST /api/automations/{id}/trigger
Manually trigger an automation.

**Response:**
```json
{
  "success": true,
  "message": "Automation triggered"
}
```

### GET /api/automations/{id}/executions
Get automation execution history.

**Query Parameters:**
- `limit` (default: 50): Maximum number of executions to return

---

## Scenes

### GET /api/scenes
Get all scenes.

**Response:**
```json
[
  {
    "id": 1,
    "name": "Movie Night",
    "description": "Dim lights for movie watching",
    "icon": "🎬",
    "device_states": [
      {
        "device_id": "light-001",
        "state": {
          "power": "on",
          "brightness": 20
        }
      }
    ],
    "enabled": true,
    "favorite": true,
    "tags": ["entertainment"],
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### GET /api/scenes/{id}
Get a specific scene.

### POST /api/scenes
Create a new scene.

**Request Body:**
```json
{
  "name": "Relax",
  "description": "Relaxing ambient lighting",
  "device_states": [
    {
      "device_id": "light-001",
      "state": {"power": "on", "brightness": 30}
    }
  ],
  "tags": ["relax"]
}
```

### PUT /api/scenes/{id}
Update a scene.

### DELETE /api/scenes/{id}
Delete a scene.

### POST /api/scenes/{id}/activate
Activate a scene (apply device states).

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "device_id": "light-001",
      "key": "brightness",
      "success": true
    }
  ]
}
```

---

## Events

### GET /api/events
Get events with optional filters.

**Query Parameters:**
- `event_type` (optional): Filter by event type
- `device_id` (optional): Filter by device ID
- `severity` (optional): Filter by severity (debug, info, warning, error, critical)
- `limit` (default: 100, max: 1000): Maximum number of events
- `offset` (default: 0): Offset for pagination

**Response:**
```json
[
  {
    "id": 1,
    "event_type": "device_state_changed",
    "device_id": "light-001",
    "automation_id": null,
    "data": {
      "state": {"power": "on"}
    },
    "message": "Device state updated",
    "severity": "info",
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### GET /api/events/{id}
Get a specific event.

---

## WebSocket

### WS /api/ws
WebSocket connection for real-time updates.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/api/ws');
```

**Client Messages:**

Subscribe to updates:
```json
{
  "type": "subscribe",
  "topic": "devices"
}
```

Unsubscribe from updates:
```json
{
  "type": "unsubscribe",
  "topic": "devices"
}
```

Ping:
```json
{
  "type": "ping"
}
```

**Server Messages:**

Device update:
```json
{
  "type": "device_update",
  "device_id": "light-001",
  "data": {
    "state": {"power": "on"}
  },
  "timestamp": "2024-01-01T00:00:00"
}
```

Automation execution:
```json
{
  "type": "automation_execution",
  "automation_id": 1,
  "data": {
    "status": "success"
  },
  "timestamp": "2024-01-01T00:00:00"
}
```

Event:
```json
{
  "type": "event",
  "data": {
    "event_type": "device_registered",
    "message": "New device registered"
  },
  "timestamp": "2024-01-01T00:00:00"
}
```

**Available Topics:**
- `devices` - All device updates
- `device:{device_id}` - Specific device updates
- `automations` - All automation executions
- `automation:{automation_id}` - Specific automation executions
- `events` - All system events

---

## Error Responses

All endpoints may return the following error responses:

**400 Bad Request:**
```json
{
  "detail": "Error message"
}
```

**404 Not Found:**
```json
{
  "detail": "Resource not found"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Internal server error"
}
```

---

## Device Types

Supported device types:
- `light` - Light bulbs, LED strips
- `switch` - On/off switches
- `sensor` - Temperature, humidity, motion sensors
- `thermostat` - Climate control
- `lock` - Smart locks
- `camera` - Security cameras
- `plug` - Smart plugs
- `fan` - Ceiling fans, portable fans
- `cover` - Blinds, curtains, garage doors
- `media_player` - TVs, speakers
- `climate` - AC units, heaters
- `vacuum` - Robot vacuums
- `unknown` - Unclassified devices

## Device Protocols

Supported protocols:
- `mqtt` - MQTT devices
- `matter` - Matter/CHIP devices
- `zigbee` - Zigbee devices (via bridge)
- `zwave` - Z-Wave devices (via bridge)
- `wifi` - WiFi-connected devices
- `http` - HTTP/REST API devices
- `upnp` - UPnP devices

## Trigger Types

Automation trigger types:
- `time` - Time-based (cron, specific time)
- `device_state` - Device state changes
- `sensor` - Sensor value changes
- `sun` - Sunrise/sunset
- `webhook` - External webhook
- `manual` - Manual trigger

## Action Types

Automation action types:
- `device_control` - Control a device
- `scene` - Activate a scene
- `notification` - Send notification
- `webhook` - Call external webhook
- `delay` - Wait for specified duration
