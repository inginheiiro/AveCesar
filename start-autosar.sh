#!/bin/bash

echo "🚗 AUTOSAR Development Stack - KISS Solution"
echo "=============================================="

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check for Docker Compose (v2 preferred, v1 fallback)
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
    echo "✅ Using Docker Compose v2: docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
    echo "✅ Using Docker Compose v1: docker-compose (legacy)"
    echo "💡 Consider upgrading to Docker Compose v2 (docker compose)"
else
    echo "❌ Docker Compose not found!"
    echo "   Please install Docker Compose:"
    echo "   • Recommended: Docker Compose v2 (docker compose)"
    echo "   • Alternative: Docker Compose v1 (docker-compose)"
    exit 1
fi

# Create directory structure
echo "📁 Creating directory structure..."
mkdir -p workspace/{src,build,config,logs,examples}
mkdir -p can-logs
mkdir -p config

# Create autosar-config.py
cat > autosar-classic/autosar-config.py << 'EOF'
#!/usr/bin/env python3
"""
AUTOSAR Configuration Helper
Simplified configuration management for AUTOSAR development
"""

import json
import os

def create_default_config():
    """Create default AUTOSAR configuration"""
    config = {
        "system": {
            "name": "SimpleECU",
            "version": "1.0.0",
            "cpu": "ARM_CORTEX_M4",
            "memory": {
                "flash": "512KB",
                "ram": "64KB"
            }
        },
        "communication": {
            "can": {
                "interfaces": ["vcan0", "vcan1"],
                "baudrate": 500000,
                "messages": [
                    {"id": "0x123", "name": "EngineData", "dlc": 8},
                    {"id": "0x124", "name": "VehicleSpeed", "dlc": 8},
                    {"id": "0x7DF", "name": "DiagnosticRequest", "dlc": 8}
                ]
            }
        },
        "runnables": [
            {
                "name": "MainTask",
                "period_ms": 100,
                "priority": 10
            },
            {
                "name": "FastTask", 
                "period_ms": 10,
                "priority": 20
            }
        ]
    }
    
    with open('/config/autosar_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Default AUTOSAR configuration created")
    return config

if __name__ == "__main__":
    create_default_config()
EOF

# Set executable permissions
chmod +x start-autosar.sh
chmod +x autosar-classic/start-dev.sh
chmod +x autosar-classic/autosar-config.py
chmod +x can-simulator/setup-vcan.sh

# Check system requirements
echo "🔍 Checking system requirements..."

# Check if running on Linux (required for CAN)
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "⚠️  Warning: CAN simulation works best on Linux"
    echo "   On macOS/Windows, some CAN features may be limited"
fi

# Check available ports
for port in 9080 9081 9082; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "⚠️  Warning: Port $port is already in use"
    fi
done

echo ""
echo "🚀 Starting AUTOSAR Development Stack..."
echo ""

# Build and start services
$COMPOSE_CMD -f docker-compose.yml up --build -d

echo ""
echo "⏳ Waiting for services to start..."
sleep 10

# Check service status
echo "📊 Service Status:"
$COMPOSE_CMD ps

echo ""
echo "✅ AUTOSAR Development Stack is ready!"
echo ""
echo "🌐 Access Points:"
echo "  📱 Main Dashboard:    http://localhost:9080"
echo "  🔧 AUTOSAR Debug:     http://localhost:9081"
echo "  📊 CAN Monitor:       http://localhost:9082"
echo ""
echo "💻 Quick Commands:"
echo "  🔨 Build example:     docker exec -it autosar-classic ./dev-helper.sh build"
echo "  📤 Send CAN message:  docker exec -it autosar-classic ./dev-helper.sh can-send"
echo "  👀 Monitor CAN:       docker exec -it autosar-classic ./dev-helper.sh can-monitor"
echo "  📋 View logs:         docker exec -it autosar-classic ./dev-helper.sh logs"
echo ""
echo "🛠️  Enter development environment:"
echo "     docker exec -it autosar-classic bash"
echo ""
echo "🛑 To stop the stack:"
echo "     $COMPOSE_CMD down"
echo ""
echo "Happy AUTOSAR development! 🚗✨"