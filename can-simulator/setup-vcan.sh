#!/bin/bash

echo "🔧 Starting CAN Network Simulator..."
echo "===================================="
echo ""

# Check if we're in a privileged container (for real CAN)
if [ -e /sys/class/net ]; then
    echo "📡 Checking for CAN support..."
    
    # Try to load CAN modules (may fail in non-privileged containers)
    modprobe can 2>/dev/null || echo "⚠️  Cannot load CAN module (non-privileged mode)"
    modprobe can-raw 2>/dev/null
    modprobe vcan 2>/dev/null
    
    # Try to create virtual CAN interfaces
    if ip link add dev vcan0 type vcan 2>/dev/null; then
        ip link set up vcan0
        echo "✅ Virtual CAN interface vcan0 created"
        
        if ip link add dev vcan1 type vcan 2>/dev/null; then
            ip link set up vcan1
            echo "✅ Virtual CAN interface vcan1 created"
        fi
        
        echo ""
        echo "📊 CAN interfaces:"
        ip link show | grep vcan
    else
        echo "⚠️  Cannot create virtual CAN (running in simulation mode)"
        echo "   This is normal in Docker without --privileged flag"
    fi
else
    echo "⚠️  No network subsystem access (container mode)"
fi

echo ""
echo "🌐 Starting CAN Monitor Web Interface..."
echo "========================================="
echo ""
echo "📱 The web interface will be available at:"
echo "   Internal: http://localhost:8080"
echo "   External: http://localhost:9082"
echo ""
echo "🚗 Features available:"
echo "   ✅ Real-time CAN message simulation"
echo "   ✅ Message injection interface"
echo "   ✅ Traffic statistics"
echo "   ✅ Message filtering and logging"
echo ""
echo "💡 Note: Running in simulation mode for maximum compatibility"
echo ""

# Create logs directory
mkdir -p /logs

# Start the web monitor (simulation mode)
echo "🚀 Starting web server..."
python3 /app/can-monitor.py
