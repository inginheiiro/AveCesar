#!/bin/bash

# AUTOSAR Development Container Startup Script

echo "🚀 Starting AUTOSAR Classic Development Environment..."
echo "=================================================="
echo ""

# Set up environment variables
export AUTOSAR_ROOT=/opt/arctic-core
export WORKSPACE=/workspace
export PATH=/opt/gcc-arm-10.3-2021.07-x86_64-aarch64-none-elf/bin:$PATH

# Display environment info
echo "📊 Environment Information:"
echo "   AUTOSAR_ROOT: $AUTOSAR_ROOT"
echo "   WORKSPACE: $WORKSPACE"
echo "   Hostname: $(hostname)"
echo "   User: $(whoami)"
echo ""

# Check if Arctic Core is available
if [ -d "$AUTOSAR_ROOT" ]; then
    echo "✅ Arctic Core found at $AUTOSAR_ROOT"
    echo "   Available OS headers:"
    find $AUTOSAR_ROOT -name "Os.h" 2>/dev/null | head -3 | sed 's/^/      - /'
else
    echo "⚠️  Arctic Core not found at $AUTOSAR_ROOT"
fi

echo ""

# Check workspace
if [ -d "$WORKSPACE" ]; then
    echo "✅ Workspace mounted at $WORKSPACE"
    echo "   Contents:"
    ls -la $WORKSPACE | head -10 | sed 's/^/      /'
else
    echo "❌ Workspace not found!"
fi

echo ""

# Check for dev-helper.sh
if [ -f "$WORKSPACE/dev-helper.sh" ]; then
    echo "✅ Development helper script available"
    chmod +x $WORKSPACE/dev-helper.sh
    echo "   Run: ./dev-helper.sh help"
else
    echo "⚠️  Development helper script not found"
fi

echo ""

# Check compilers
echo "🔧 Available Compilers:"
if command -v gcc &> /dev/null; then
    echo "   ✅ GCC: $(gcc --version | head -1)"
else
    echo "   ❌ GCC not found"
fi

if command -v aarch64-none-elf-gcc &> /dev/null; then
    echo "   ✅ ARM: $(aarch64-none-elf-gcc --version | head -1)"
else
    echo "   ⚠️  ARM toolchain not found"
fi

echo ""
echo "📋 Quick Start Commands:"
echo "   Build:  ./dev-helper.sh build"
echo "   Run:    ./dev-helper.sh run"
echo "   Test:   ./dev-helper.sh test"
echo "   Clean:  ./dev-helper.sh clean"
echo "   Info:   ./dev-helper.sh info"
echo ""
echo "🎯 Ready for AUTOSAR development!"
echo ""

# Keep container running
echo "💡 Container is running. Use 'docker exec -it autosar-classic bash' to connect."
echo "   Press Ctrl+C to stop the container."

# Start a simple HTTP server for debug info (optional)
if command -v python3 &> /dev/null; then
    echo ""
    echo "🌐 Starting debug server on port 8081 (exposed as 9081)..."
    cd $WORKSPACE
    python3 -m http.server 8081 --bind 0.0.0.0 2>/dev/null || \
    tail -f /dev/null
else
    # Keep container alive
    tail -f /dev/null
fi
