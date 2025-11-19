"""Main FastAPI application."""
import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os

from app.config import settings
from app.database import init_db
from app.api import devices, automations, scenes, events, websocket

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("Starting Home Automation Hub")

    # Initialize database
    await init_db()
    logger.info("Database initialized")

    # Initialize MQTT handler
    from mqtt_handler import mqtt_handler
    connected = await mqtt_handler.connect()
    if not connected:
        logger.warning("MQTT connection failed - continuing without MQTT")

    # Initialize device manager
    from device_manager import device_manager
    await device_manager.initialize()

    # Initialize automation engine
    from automation_engine import AutomationEngine
    import automation_engine as ae_module
    ae_module.automation_engine = AutomationEngine(device_manager, mqtt_handler)
    await ae_module.automation_engine.initialize()

    logger.info("Home Automation Hub started successfully")

    yield

    # Cleanup
    logger.info("Shutting down Home Automation Hub")

    if ae_module.automation_engine:
        await ae_module.automation_engine.stop()

    mqtt_handler.disconnect()

    logger.info("Home Automation Hub stopped")


# Create FastAPI app
app = FastAPI(
    title="Home Automation Hub",
    description="Unified home automation hub for IoT devices, sensors, and automations",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(devices.router, prefix="/api")
app.include_router(automations.router, prefix="/api")
app.include_router(scenes.router, prefix="/api")
app.include_router(events.router, prefix="/api")
app.include_router(websocket.router, prefix="/api")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Home Automation Hub</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
            }
            h1 { color: #333; }
            .info { background: #f0f0f0; padding: 15px; border-radius: 5px; }
            a { color: #0066cc; text-decoration: none; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1>Home Automation Hub</h1>
        <div class="info">
            <p><strong>API Documentation:</strong> <a href="/docs">/docs</a></p>
            <p><strong>API Endpoints:</strong></p>
            <ul>
                <li><a href="/api/devices">Devices</a></li>
                <li><a href="/api/automations">Automations</a></li>
                <li><a href="/api/scenes">Scenes</a></li>
                <li><a href="/api/events">Events</a></li>
            </ul>
            <p><strong>WebSocket:</strong> /api/ws</p>
        </div>
    </body>
    </html>
    """


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    from mqtt_handler import mqtt_handler
    from device_manager import device_manager

    return {
        "status": "healthy",
        "mqtt_connected": mqtt_handler.connected,
        "devices_count": len(device_manager.devices),
    }


if __name__ == "__main__":
    import uvicorn

    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("database", exist_ok=True)

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
