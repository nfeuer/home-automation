# Home Automation Hub

A unified home automation hub for controlling and coordinating IoT devices, sensors, and automations across your home infrastructure. Built with Python (FastAPI), React, and full support for Matter, MQTT, and other smart home protocols.

## Features

### Device Integration
- **MQTT Broker Integration** - Connect MQTT-based devices
- **Matter/CHIP Support** - Native support for Matter smart home devices
- **Multi-Protocol** - Support for Zigbee, Z-Wave, WiFi, HTTP, and UPnP devices
- **Auto-Discovery** - Automatic device discovery via mDNS, UPnP, and Matter
- **Device Grouping** - Organize devices by rooms and zones
- **Real-time State Sync** - WebSocket-based real-time device state updates

### Automation Engine
- **Time-Based Triggers** - Cron expressions and specific times
- **Device State Triggers** - React to device state changes
- **Sensor Triggers** - Trigger on sensor value changes
- **Conditions** - Time, device state, and sun-based conditions
- **Action Chains** - Execute multiple actions in sequence
- **Flexible Modes** - Single, parallel, queued, or restart execution modes

### Scene Management
- **Device State Snapshots** - Save and restore device states
- **Quick Activation** - One-click scene activation
- **Favorites** - Mark frequently used scenes
- **Tags & Organization** - Organize scenes with tags

### Monitoring & Logging
- **Device State History** - Track device state changes over time
- **Automation Execution Logs** - Detailed logs of automation runs
- **Event Timeline** - System-wide event logging
- **Performance Metrics** - Monitor system health

### User Interface
- **Modern Web Dashboard** - React-based responsive web interface
- **Device Control** - Direct device control from the UI
- **Automation Management** - Create and manage automation rules
- **Scene Builder** - Visual scene creation
- **Real-time Updates** - WebSocket-powered live updates

## Architecture

```
┌─────────────────┐
│   Web Frontend  │ (React)
│   Port: 3000    │
└────────┬────────┘
         │
         │ HTTP/WebSocket
         │
┌────────▼────────┐
│  FastAPI Server │ (Python)
│   Port: 8000    │
└────────┬────────┘
         │
    ┌────┴────┬──────────┬──────────┐
    │         │          │          │
┌───▼───┐ ┌──▼───┐ ┌────▼────┐ ┌──▼──────┐
│ MQTT  │ │Matter│ │ Device  │ │Database │
│Handler│ │ Ctrl │ │ Manager │ │(SQLite) │
└───┬───┘ └──┬───┘ └────┬────┘ └─────────┘
    │        │          │
    │        │          │
┌───▼────────▼──────────▼───┐
│      IoT Devices          │
│  (Lights, Sensors, etc.)  │
└───────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- MQTT broker (e.g., Mosquitto) - optional
- Git

### Quick Start

1. **Clone the repository:**
```bash
git clone <repository-url>
cd home-automation
```

2. **Set up the backend:**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp ../.env.example .env

# Edit .env with your configuration
nano .env
```

3. **Set up the frontend:**
```bash
cd ../frontend

# Install dependencies
npm install
```

4. **Start the services:**

Backend (in one terminal):
```bash
cd backend
source venv/bin/activate
python -m app.main
```

Frontend (in another terminal):
```bash
cd frontend
npm run dev
```

5. **Access the application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Database
DATABASE_URL=sqlite:///./database/home_automation.db

# MQTT Configuration
MQTT_BROKER_HOST=localhost
MQTT_BROKER_PORT=1883
MQTT_USERNAME=
MQTT_PASSWORD=
MQTT_CLIENT_ID=home-automation-hub

# Matter Configuration
MATTER_ENABLED=true
MATTER_VENDOR_ID=0xFFF1
MATTER_PRODUCT_ID=0x8000
MATTER_DISCRIMINATOR=3840
MATTER_PASSCODE=20202021

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=false
SECRET_KEY=change-this-to-a-random-secret-key

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/home-automation.log

# Security
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# Integrations
IFTTT_WEBHOOK_KEY=
WEATHER_API_KEY=
TIMEZONE=UTC
```

### YAML Configuration

Edit `config/config.yaml` for advanced settings:

```yaml
server:
  host: 0.0.0.0
  port: 8000

mqtt:
  broker:
    host: localhost
    port: 1883

matter:
  enabled: true
  storage_path: "./matter-data"

automation:
  enabled: true
  max_concurrent: 10
  execution_timeout: 300

devices:
  discovery:
    enabled: true
    interval: 300
    protocols:
      - mqtt
      - matter
      - upnp
      - mdns
```

## Usage

### Device Integration

#### MQTT Devices

1. **Configure MQTT broker** in `.env`:
```env
MQTT_BROKER_HOST=mqtt.example.com
MQTT_BROKER_PORT=1883
```

2. **Device topics** follow the pattern:
- State: `home/devices/{device_id}/state`
- Command: `home/devices/{device_id}/command`

3. **Example MQTT message** (state update):
```json
{
  "power": "on",
  "brightness": 75,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

#### Matter Devices

1. **Enable Matter** in `.env`:
```env
MATTER_ENABLED=true
```

2. **Commission devices** using the Matter commissioning process

3. **Auto-discovery** will find Matter devices on your network

#### Manual Device Registration

Use the API to register devices:

```bash
curl -X POST http://localhost:8000/api/devices \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "light-001",
    "name": "Living Room Light",
    "device_type": "light",
    "protocol": "mqtt",
    "room": "living_room",
    "capabilities": ["power", "brightness"],
    "connection_info": {
      "mqtt_topic": "home/lights/living-room"
    }
  }'
```

### Creating Automations

#### Via Web Interface

1. Navigate to **Automations** page
2. Click **Create Automation**
3. Configure triggers, conditions, and actions
4. Save and enable the automation

#### Via API

```bash
curl -X POST http://localhost:8000/api/automations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Morning Routine",
    "description": "Turn on lights at 6 AM on weekdays",
    "enabled": true,
    "triggers": [
      {
        "type": "time",
        "cron": "0 6 * * 1-5"
      }
    ],
    "conditions": [],
    "actions": [
      {
        "type": "device_control",
        "device_id": "light-001",
        "command": "turn_on",
        "parameters": {
          "brightness": 50
        }
      }
    ]
  }'
```

#### Automation Examples

**Temperature-based fan control:**
```json
{
  "name": "Auto Fan",
  "triggers": [
    {
      "type": "device_state",
      "device_id": "temp-sensor-001",
      "state": {
        "temperature": {
          "operator": "gt",
          "value": 25
        }
      }
    }
  ],
  "actions": [
    {
      "type": "device_control",
      "device_id": "fan-001",
      "command": "turn_on"
    }
  ]
}
```

**Sunset lighting:**
```json
{
  "name": "Sunset Lights",
  "triggers": [
    {
      "type": "sun",
      "event": "sunset"
    }
  ],
  "actions": [
    {
      "type": "scene",
      "scene_id": "evening-scene"
    }
  ]
}
```

### Creating Scenes

#### Via Web Interface

1. Navigate to **Scenes** page
2. Click **Create Scene**
3. Select devices and set desired states
4. Save the scene

#### Via API

```bash
curl -X POST http://localhost:8000/api/scenes \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Movie Night",
    "description": "Dim lights for movie watching",
    "device_states": [
      {
        "device_id": "light-001",
        "state": {
          "power": "on",
          "brightness": 20
        }
      },
      {
        "device_id": "light-002",
        "state": {
          "power": "off"
        }
      }
    ],
    "tags": ["entertainment"]
  }'
```

### WebSocket Real-time Updates

Connect to WebSocket for live updates:

```javascript
const ws = new WebSocket('ws://localhost:8000/api/ws');

ws.onopen = () => {
  // Subscribe to device updates
  ws.send(JSON.stringify({
    type: 'subscribe',
    topic: 'devices'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received update:', data);
};
```

## Deployment

### Raspberry Pi

1. **Install dependencies:**
```bash
sudo apt update
sudo apt install python3-pip nodejs npm mosquitto mosquitto-clients
```

2. **Clone and setup:**
```bash
git clone <repository-url>
cd home-automation
```

3. **Follow installation steps** from Quick Start section

4. **Create systemd service** for auto-start:

Create `/etc/systemd/system/home-automation.service`:
```ini
[Unit]
Description=Home Automation Hub
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/home-automation/backend
ExecStart=/home/pi/home-automation/backend/venv/bin/python -m app.main
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable home-automation
sudo systemctl start home-automation
```

### Docker

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./database:/app/database
      - ./logs:/app/logs
    environment:
      - DATABASE_URL=sqlite:///./database/home_automation.db
      - MQTT_BROKER_HOST=mqtt
    depends_on:
      - mqtt

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

  mqtt:
    image: eclipse-mosquitto:latest
    ports:
      - "1883:1883"
      - "9001:9001"
    volumes:
      - ./mosquitto/config:/mosquitto/config
      - ./mosquitto/data:/mosquitto/data
```

Run with:
```bash
docker-compose up -d
```

## Integrations

### IFTTT Webhooks

Configure IFTTT webhook key in `.env`:
```env
IFTTT_WEBHOOK_KEY=your-webhook-key
```

Use webhook action in automations:
```json
{
  "type": "webhook",
  "url": "https://maker.ifttt.com/trigger/{event}/with/key/{key}",
  "method": "POST",
  "data": {
    "value1": "Device triggered"
  }
}
```

### Voice Assistants

The API can be integrated with voice assistants via:
- Google Home (via Google Assistant Actions)
- Amazon Alexa (via Alexa Skills)
- Apple HomeKit (via Homebridge)

### Calendar Integration

Automations can be triggered from calendar events (implementation ready).

## Troubleshooting

### MQTT Connection Issues

1. Check MQTT broker is running:
```bash
sudo systemctl status mosquitto
```

2. Test MQTT connection:
```bash
mosquitto_sub -h localhost -t "home/#" -v
```

3. Verify credentials in `.env`

### Matter Device Discovery

1. Ensure devices are commissioned
2. Check network connectivity
3. Verify Matter is enabled in config
4. Check logs for Matter controller errors

### Database Issues

Reset database:
```bash
rm database/home_automation.db
python -m app.main  # Will recreate database
```

### Frontend Build Issues

Clear cache and reinstall:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

## API Documentation

Full API documentation is available at:
- Interactive docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Detailed API guide: [docs/API.md](docs/API.md)

## Development

### Running Tests

Backend:
```bash
cd backend
pytest
```

Frontend:
```bash
cd frontend
npm test
```

### Code Structure

```
home-automation/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── models/       # Database models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   ├── config.py     # Configuration
│   │   ├── database.py   # Database setup
│   │   └── main.py       # FastAPI app
│   ├── mqtt-handler.py   # MQTT client
│   ├── device-manager.py # Device management
│   ├── automation-engine.py # Automation engine
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API clients
│   │   └── App.jsx       # Main app
│   └── package.json
├── config/
│   └── config.yaml       # YAML configuration
├── docs/
│   └── API.md           # API documentation
└── README.md
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: <repository-url>/issues
- Documentation: See docs/ directory

## Roadmap

- [ ] Mobile app (React Native)
- [ ] Voice control integration
- [ ] Advanced analytics and insights
- [ ] Energy monitoring
- [ ] Geofencing support
- [ ] Multi-user support with permissions
- [ ] Cloud sync (optional)
- [ ] Plugin system for custom integrations

## Acknowledgments

- FastAPI for the excellent web framework
- Matter for the unified smart home standard
- Paho MQTT for MQTT client implementation
- React for the frontend framework
