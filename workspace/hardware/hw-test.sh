#!/bin/bash

# Hardware Test Helper Script

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_color() {
    echo -e "${2}${1}${NC}"
}

# Main command handler
case "${1:-help}" in
    "gpio")
        print_color "🔌 Testing GPIO..." "$BLUE"
        cd /workspace/hardware
        make gpio_test
        ./gpio_test
        ;;
        
    "i2c")
        print_color "🔗 Testing I2C..." "$BLUE"
        cd /workspace/hardware
        make i2c_test
        ./i2c_test
        ;;
        
    "uart")
        print_color "📡 Testing UART..." "$BLUE"
        cd /workspace/hardware
        make uart_test
        ./uart_test
        ;;
        
    "sensors")
        print_color "🌡️ Testing Sensors..." "$BLUE"
        cd /workspace/hardware
        make sensor_test
        ./sensor_test
        ;;
        
    "can")
        print_color "🚗 Testing CAN..." "$BLUE"
        cd /workspace/hardware
        make can_test
        ./can_test
        ;;
        
    "all")
        print_color "🧪 Running all hardware tests..." "$YELLOW"
        cd /workspace/hardware
        make all
        make test
        ;;
        
    "build")
        print_color "🔨 Building hardware tests..." "$BLUE"
        cd /workspace/hardware
        make all
        print_color "✅ Build complete!" "$GREEN"
        ;;
        
    "clean")
        print_color "🧹 Cleaning..." "$YELLOW"
        cd /workspace/hardware
        make clean
        ;;
        
    "status")
        print_color "📊 Hardware Simulator Status" "$BLUE"
        echo "GPIO: http://localhost:8081"
        echo "I2C:  http://localhost:8082"
        echo "Sensors: http://localhost:8083"
        ;;
        
    "help"|*)
        print_color "🛠️ Hardware Test Helper" "$BLUE"
        echo ""
        echo "Usage: $0 [command]"
        echo ""
        echo "Commands:"
        echo "  gpio    - Test GPIO functionality"
        echo "  i2c     - Test I2C communication"
        echo "  uart    - Test UART serial"
        echo "  sensors - Test sensor simulation"
        echo "  can     - Test CAN bus"
        echo "  all     - Run all tests"
        echo "  build   - Build test programs"
        echo "  clean   - Clean build artifacts"
        echo "  status  - Show simulator status"
        echo "  help    - Show this help"
        echo ""
        echo "Examples:"
        echo "  $0 gpio    # Test GPIO pins"
        echo "  $0 i2c     # Test I2C devices"
        echo "  $0 all     # Run all tests"
        ;;
esac
