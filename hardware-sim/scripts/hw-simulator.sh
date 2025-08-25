#!/bin/bash

echo "🔧 Starting Hardware Simulator..."
echo "================================="
echo ""

# Start virtual hardware interfaces
echo "📡 Initializing virtual hardware..."

# Create virtual serial ports (if privileged)
if [ -w /dev ]; then
    socat -d -d pty,raw,echo=0,link=/dev/ttyV0 pty,raw,echo=0,link=/dev/ttyV1 2>/dev/null &
    socat -d -d pty,raw,echo=0,link=/dev/ttyV2 pty,raw,echo=0,link=/dev/ttyV3 2>/dev/null &
    echo "✅ Virtual UART ports created"
else
    echo "⚠️  Cannot create virtual UART (non-privileged mode)"
fi

# Start all simulators
echo "Starting GPIO simulator on port 8081..."
python3 /hardware/tools/gpio-simulator.py &
sleep 1

echo "Starting I2C simulator on port 8082..."
python3 /hardware/tools/i2c-simulator.py &
sleep 1

echo "Starting Sensor simulator on port 8083..."
python3 /hardware/tools/sensor-simulator.py &
sleep 1

echo "Starting Wireless simulator on port 8084..."
python3 /hardware/tools/wireless-simulator.py &
sleep 1

echo "Starting Serial/Analog simulator on port 8085..."
python3 /hardware/tools/serial-analog-simulator.py &
sleep 1

echo "Starting Power Management simulator on port 8086..."
python3 /hardware/tools/power-simulator.py &
sleep 1

echo ""
echo "✅ Hardware Simulator Ready!"
echo ""
echo "📊 Available interfaces:"
echo "   GPIO Control:      http://localhost:8081 (port 9084 external)"
echo "   I2C Simulator:     http://localhost:8082 (port 9085 external)"
echo "   Sensor Dashboard:  http://localhost:8083 (port 9086 external)"
echo "   Wireless (WiFi/BT): http://localhost:8084 (port 9087 external)"
echo "   Serial & Analog:   http://localhost:8085 (port 9088 external)"
echo "   Power Management:  http://localhost:8086 (port 9089 external)"
echo ""
echo "💡 Use hw-status to check status"
echo "   Use hw-reset to reset all simulations"
echo ""

# Keep container running
tail -f /dev/null
