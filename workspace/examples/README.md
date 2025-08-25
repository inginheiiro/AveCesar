# AUTOSAR Examples

This directory contains example AUTOSAR applications.

## Available Examples

1. **Basic ECU** - Simple ECU with OS and CAN
2. **Sensor ECU** - ECU reading sensor data via I2C
3. **Gateway ECU** - CAN message routing

## How to Use

```bash
# Copy example to src directory
cp examples/basic_ecu.c src/

# Build
./dev-helper.sh build

# Run
./dev-helper.sh run
```