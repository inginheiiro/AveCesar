# AUTOSAR Development Environment with Hardware Simulation

A containerized AUTOSAR Classic R4.4 development environment with comprehensive hardware simulation for PCB testing and firmware development.

## 🎯 Purpose

This repository provides a complete development and testing environment that allows you to:
- Develop AUTOSAR ECU applications without physical hardware
- Test firmware before PCBs are manufactured
- Simulate hardware peripherals (GPIO, I2C, SPI, CAN, etc.)
- Validate communication protocols and power sequencing
- Debug safely without risk of damaging real hardware

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed and running
- 4GB RAM minimum
- Windows 10/11 or Linux
- Port range 9080-9089 available

### Start the Environment

**Windows:**
```bash
# Run the start script
start-autosar.bat

# Or manually with Docker Compose
docker-compose up -d
```

**Linux/Mac:**
```bash
# Run the start script
./start-autosar.sh

# Or manually with Docker Compose
docker compose up -d
```

The system will automatically:
1. Build all Docker containers
2. Start all services
3. Open the dashboard in your browser

## 📦 Services

The environment consists of 4 main services:

| Service | Purpose | Access Port |
|---------|---------|-------------|
| **autosar-classic** | AUTOSAR development environment with ARM toolchain | 9081 |
| **hardware-sim** | Hardware peripheral simulators (GPIO, I2C, sensors, etc.) | 9084-9089 |
| **can-simulator** | CAN bus network simulation and monitoring | 9082 |
| **dev-dashboard** | Central web interface for all tools | 9080 |

## 🌐 Web Interfaces

Once running, access these interfaces:

| Interface | URL | Description |
|-----------|-----|-------------|
| **Main Dashboard** | http://localhost:9080 | Central control panel |
| **CAN Monitor** | http://localhost:9082 | Real-time CAN traffic |
| **GPIO Control** | http://localhost:9084 | 40 virtual GPIO pins |
| **I2C Devices** | http://localhost:9085 | EEPROM, RTC, sensors |
| **Sensor Dashboard** | http://localhost:9086 | Temperature, IMU, etc. |
| **Wireless** | http://localhost:9087 | WiFi/Bluetooth testing |
| **Serial & Analog** | http://localhost:9088 | UART, SPI, ADC/DAC |
| **Power Management** | http://localhost:9089 | Power sequencing |

## 💻 Development Workflow

### 1. Enter Development Container
```bash
docker exec -it autosar-classic bash
```

### 2. Build Your Application
```bash
# Inside the container
cd /workspace/examples
make

# Or use the helper script
./dev-helper.sh build
```

### 3. Run Your ECU
```bash
./dev-helper.sh run
```

### 4. Monitor CAN Messages
Open http://localhost:9082 in your browser to see real-time CAN traffic.

## 📁 Project Structure

```
cesar/
├── autosar-classic/     # AUTOSAR development container
├── hardware-sim/        # Hardware simulation tools
├── can-simulator/       # CAN network simulator
├── dashboard/           # Web dashboard interface
├── workspace/           # Your code goes here
│   ├── src/            # Source files
│   ├── build/          # Build output
│   └── examples/       # Example ECU code
├── config/             # Configuration files
└── docker-compose.yml  # Container orchestration
```

## 🔧 Common Tasks

### Send a CAN Message
```bash
docker exec -it autosar-classic ./dev-helper.sh can-send
```

### View Logs
```bash
docker exec -it autosar-classic ./dev-helper.sh logs
```

### Rebuild Everything
```bash
# Windows
rebuild.bat

# Linux
./rebuild-enhanced.sh
```

### Stop All Services
```bash
docker-compose down
```

### Remove Everything (Clean Start)
```bash
docker-compose down -v
docker-compose up --build -d
```

## 🎯 Use Cases

### For Firmware Development
1. Write code in `workspace/src/`
2. Build using ARM toolchain
3. Test with hardware simulators
4. Debug without physical hardware

### For PCB Testing
1. Validate communication protocols (I2C, SPI, UART, CAN)
2. Test power sequencing and protection
3. Verify GPIO and interrupt handling
4. Simulate sensor inputs

### For Learning AUTOSAR
1. Study example code in `workspace/examples/`
2. Experiment with CAN communication
3. Learn ECU development concepts
4. Practice without expensive hardware

## ⚙️ Configuration

Main configuration file: `config/autosar_config.json`

Modify to:
- Change CAN message definitions
- Adjust task scheduling
- Configure diagnostic services
- Set development options

## 🐛 Troubleshooting

### Port Already in Use
If you see "Port 90XX is already in use":
```bash
# Windows: Find process using port
netstat -ano | findstr :9080

# Stop conflicting service or change ports in docker-compose.yml
```

### Docker Not Starting
1. Ensure Docker Desktop is running
2. Check Docker has enough resources (Settings → Resources)
3. Restart Docker Desktop

### Can't Access Web Interfaces
1. Wait 15-30 seconds after starting (services need time to initialize)
2. Check firewall settings
3. Try http://127.0.0.1:9080 instead of localhost

## 📚 Documentation

- [PCB Testing Guide](PCB_TESTING_GUIDE.md) - Detailed hardware testing capabilities
- [Example ECU Code](workspace/examples/README.md) - Sample implementations

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review example code in `workspace/examples/`
3. Inspect container logs: `docker-compose logs [service-name]`

---

**Remember:** This is a simulation environment. While excellent for development and initial testing, always validate with real hardware before production deployment.
