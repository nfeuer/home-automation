#!/bin/bash

# Home Automation Hub - Start Script

echo "================================================"
echo "  Home Automation Hub - Starting Services"
echo "================================================"

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file with your configuration"
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p database logs matter-data mosquitto/{config,data,log}

# Create mosquitto config if it doesn't exist
if [ ! -f mosquitto/config/mosquitto.conf ]; then
    echo "Creating Mosquitto configuration..."
    cat > mosquitto/config/mosquitto.conf <<EOF
listener 1883
allow_anonymous true
persistence true
persistence_location /mosquitto/data/
log_dest file /mosquitto/log/mosquitto.log
EOF
fi

# Check if running with Docker
if command -v docker-compose &> /dev/null || command -v docker &> /dev/null; then
    echo ""
    echo "Starting services with Docker Compose..."
    docker-compose up -d

    echo ""
    echo "Services started successfully!"
    echo ""
    echo "Access the application at:"
    echo "  - Frontend:  http://localhost:3000"
    echo "  - Backend:   http://localhost:8000"
    echo "  - API Docs:  http://localhost:8000/docs"
    echo ""
    echo "View logs with: docker-compose logs -f"
    echo "Stop services with: docker-compose down"
else
    echo ""
    echo "Docker not found. Starting services manually..."

    # Start MQTT broker if available
    if command -v mosquitto &> /dev/null; then
        echo "Starting Mosquitto MQTT broker..."
        mosquitto -c mosquitto/config/mosquitto.conf -d
    else
        echo "Warning: Mosquitto not found. MQTT features will be unavailable."
    fi

    # Start backend
    echo "Starting backend server..."
    cd backend

    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        echo "Creating Python virtual environment..."
        python3 -m venv venv
    fi

    # Activate virtual environment
    source venv/bin/activate

    # Install dependencies
    echo "Installing Python dependencies..."
    pip install -r requirements.txt -q

    # Start backend in background
    python -m app.main &
    BACKEND_PID=$!
    echo "Backend started (PID: $BACKEND_PID)"

    cd ..

    # Start frontend
    echo "Starting frontend server..."
    cd frontend

    # Install dependencies if needed
    if [ ! -d "node_modules" ]; then
        echo "Installing Node.js dependencies..."
        npm install
    fi

    # Start frontend in background
    npm run dev &
    FRONTEND_PID=$!
    echo "Frontend started (PID: $FRONTEND_PID)"

    cd ..

    echo ""
    echo "Services started successfully!"
    echo ""
    echo "Access the application at:"
    echo "  - Frontend:  http://localhost:3000"
    echo "  - Backend:   http://localhost:8000"
    echo "  - API Docs:  http://localhost:8000/docs"
    echo ""
    echo "Process IDs:"
    echo "  - Backend:  $BACKEND_PID"
    echo "  - Frontend: $FRONTEND_PID"
    echo ""
    echo "To stop the services, press Ctrl+C"

    # Wait for user interrupt
    wait
fi
