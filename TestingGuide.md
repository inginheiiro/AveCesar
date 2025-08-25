# Testing Guide - External Container Testing

This guide explains how to connect and test each container from outside the Docker environment using various programming languages.

## 🛠️ Recommended Languages & Tools

- **Python** - Best for automation and complex testing
- **curl** - Quick command-line testing
- **Node.js** - Good for web API testing
- **Postman** - GUI tool for API testing
- **WebSocket clients** - For real-time connections

## 📦 Container Testing

### 1. Dashboard Container (Port 9080)

The dashboard is a static web server with HTML interface.

#### Test with curl
```bash
# Check if dashboard is running
curl -I http://localhost:9080

# Get the main page
curl http://localhost:9080
```

#### Test with Python
```python
import requests

def test_dashboard():
    """Test if dashboard is accessible"""
    try:
        response = requests.get('http://localhost:9080')
        if response.status_code == 200:
            print("✅ Dashboard is running")
            print(f"Page size: {len(response.content)} bytes")
        else:
            print(f"❌ Dashboard returned: {response.status_code}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    test_dashboard()
```

#### Test with Node.js
```javascript
const http = require('http');

function testDashboard() {
    http.get('http://localhost:9080', (res) => {
        console.log(`✅ Dashboard status: ${res.statusCode}`);
        res.on('data', (chunk) => {
            console.log(`Received ${chunk.length} bytes`);
        });
    }).on('error', (err) => {
        console.error(`❌ Error: ${err.message}`);
    });
}

testDashboard();
```

---

### 2. CAN Simulator (Port 9082)

The CAN simulator provides a web interface and API for CAN message simulation.

#### Test with curl
```bash
# Get CAN status
curl http://localhost:9082/api/status

# Get recent messages
curl http://localhost:9082/api/messages
```

#### Test with Python - CAN Monitor
```python
import requests
import time
import json

class CANTester:
    def __init__(self, base_url="http://localhost:9082"):
        self.base_url = base_url
    
    def get_status(self):
        """Get CAN network status"""
        response = requests.get(f"{self.base_url}/api/status")
        return response.json()
    
    def get_messages(self):
        """Get recent CAN messages"""
        response = requests.get(f"{self.base_url}/api/messages")
        return response.json()
    
    def monitor_can(self, duration=10):
        """Monitor CAN traffic for specified duration"""
        print(f"📊 Monitoring CAN traffic for {duration} seconds...")
        start_time = time.time()
        
        while time.time() - start_time < duration:
            status = self.get_status()
            messages = self.get_messages()
            
            print(f"Connected: {status.get('connected', False)}")
            print(f"Messages: {len(messages)}")
            
            # Show last 3 messages
            for msg in messages[-3:]:
                print(f"  ID: {msg.get('id')} Data: {msg.get('data')}")
            
            time.sleep(1)
            print("-" * 40)

if __name__ == "__main__":
    tester = CANTester()
    
    # Check status
    status = tester.get_status()
    print(f"CAN Status: {json.dumps(status, indent=2)}")
    
    # Monitor traffic
    tester.monitor_can(5)
```

#### Test with WebSocket (Python)
```python
import websocket
import json

def on_message(ws, message):
    data = json.loads(message)
    print(f"CAN Message: ID={data['id']}, Data={data['data']}")

def on_error(ws, error):
    print(f"Error: {error}")

def test_can_websocket():
    """Connect to CAN simulator via WebSocket"""
    ws = websocket.WebSocketApp("ws://localhost:9082/ws",
                                on_message=on_message,
                                on_error=on_error)
    ws.run_forever()

# Note: Implement WebSocket endpoint if not available
```

---

### 3. Hardware Simulator (Ports 9084-9089)

Multiple hardware simulators on different ports.

#### 3.1 GPIO Control (Port 9084)

##### Test with Python - GPIO Control
```python
import requests
import json

class GPIOTester:
    def __init__(self, base_url="http://localhost:9084"):
        self.base_url = base_url
    
    def get_all_pins(self):
        """Get status of all GPIO pins"""
        response = requests.get(f"{self.base_url}/gpio/status")
        return response.json()
    
    def set_pin_mode(self, pin, mode):
        """Set GPIO pin mode (input/output)"""
        data = {"mode": mode}
        response = requests.post(
            f"{self.base_url}/gpio/{pin}/mode",
            json=data
        )
        return response.json()
    
    def set_pin_value(self, pin, value):
        """Set GPIO pin value (0/1)"""
        data = {"value": value}
        response = requests.post(
            f"{self.base_url}/gpio/{pin}/value",
            json=data
        )
        return response.json()
    
    def read_pin(self, pin):
        """Read GPIO pin value"""
        response = requests.get(f"{self.base_url}/gpio/{pin}/value")
        return response.json()
    
    def set_pwm(self, pin, frequency=1000, duty_cycle=50):
        """Configure PWM on pin"""
        data = {
            "frequency": frequency,
            "duty_cycle": duty_cycle
        }
        response = requests.post(
            f"{self.base_url}/gpio/{pin}/pwm",
            json=data
        )
        return response.json()
    
    def blink_led(self, pin=7, times=5):
        """Blink an LED on specified pin"""
        print(f"💡 Blinking LED on GPIO {pin}")
        
        # Set pin to output mode
        self.set_pin_mode(pin, "output")
        
        # Blink
        for i in range(times):
            self.set_pin_value(pin, 1)
            print(f"  LED ON")
            time.sleep(0.5)
            
            self.set_pin_value(pin, 0)
            print(f"  LED OFF")
            time.sleep(0.5)

if __name__ == "__main__":
    import time
    
    gpio = GPIOTester()
    
    # Test 1: Read all pins
    pins = gpio.get_all_pins()
    print(f"Total GPIO pins: {len(pins)}")
    
    # Test 2: Blink LED
    gpio.blink_led(pin=7, times=3)
    
    # Test 3: Test PWM
    gpio.set_pin_mode(18, "output")
    gpio.set_pwm(18, frequency=1000, duty_cycle=75)
    print("✅ PWM configured on pin 18")
```

##### Test with curl
```bash
# Get all GPIO status
curl http://localhost:9084/gpio/status

# Set pin 7 to output
curl -X POST http://localhost:9084/gpio/7/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"output"}'

# Set pin 7 HIGH
curl -X POST http://localhost:9084/gpio/7/value \
  -H "Content-Type: application/json" \
  -d '{"value":1}'
```

#### 3.2 I2C Simulator (Port 9085)

##### Test with Python - I2C Devices
```python
import requests
import json

class I2CTester:
    def __init__(self, base_url="http://localhost:9085"):
        self.base_url = base_url
    
    def scan_bus(self):
        """Scan I2C bus for devices"""
        response = requests.get(f"{self.base_url}/i2c/scan")
        return response.json()
    
    def read_device(self, address, register, length=1):
        """Read from I2C device"""
        params = {
            "register": register,
            "length": length
        }
        response = requests.get(
            f"{self.base_url}/i2c/device/{hex(address)}/read",
            params=params
        )
        return response.json()
    
    def write_device(self, address, register, data):
        """Write to I2C device"""
        payload = {
            "register": register,
            "data": data
        }
        response = requests.post(
            f"{self.base_url}/i2c/device/{hex(address)}/write",
            json=payload
        )
        return response.json()
    
    def read_temperature(self):
        """Read temperature from sensor at 0x48"""
        temp_data = self.read_device(0x48, 0x00, 2)
        if temp_data.get('success'):
            # Convert raw data to temperature
            raw = temp_data['data']
            temp_c = ((raw[0] << 8) | raw[1]) / 256.0
            return temp_c
        return None
    
    def test_eeprom(self):
        """Test EEPROM read/write at 0x50"""
        print("📝 Testing EEPROM...")
        
        # Write data
        test_data = [0xDE, 0xAD, 0xBE, 0xEF]
        result = self.write_device(0x50, 0x00, test_data)
        print(f"  Write: {result}")
        
        # Read back
        read_data = self.read_device(0x50, 0x00, 4)
        print(f"  Read: {read_data}")
        
        if read_data.get('data') == test_data:
            print("  ✅ EEPROM test passed")
        else:
            print("  ❌ EEPROM test failed")

if __name__ == "__main__":
    i2c = I2CTester()
    
    # Scan bus
    devices = i2c.scan_bus()
    print(f"I2C Devices found: {devices}")
    
    # Read temperature
    temp = i2c.read_temperature()
    if temp:
        print(f"Temperature: {temp:.2f}°C")
    
    # Test EEPROM
    i2c.test_eeprom()
```

#### 3.3 Sensor Dashboard (Port 9086)

##### Test with Python - Sensor Data
```python
import requests
import json
import time

class SensorTester:
    def __init__(self, base_url="http://localhost:9086"):
        self.base_url = base_url
    
    def get_all_sensors(self):
        """Get all sensor readings"""
        response = requests.get(f"{self.base_url}/sensors/all")
        return response.json()
    
    def get_sensor(self, sensor_type):
        """Get specific sensor reading"""
        response = requests.get(f"{self.base_url}/sensors/{sensor_type}")
        return response.json()
    
    def monitor_sensors(self, duration=10):
        """Monitor all sensors for specified duration"""
        print(f"📊 Monitoring sensors for {duration} seconds...")
        start_time = time.time()
        
        while time.time() - start_time < duration:
            sensors = self.get_all_sensors()
            
            print("\n--- Sensor Readings ---")
            for sensor, value in sensors.items():
                if isinstance(value, dict):
                    print(f"{sensor}:")
                    for k, v in value.items():
                        print(f"  {k}: {v}")
                else:
                    print(f"{sensor}: {value}")
            
            time.sleep(2)
    
    def test_imu(self):
        """Test IMU (accelerometer/gyroscope)"""
        imu_data = self.get_sensor("imu")
        
        print("🎯 IMU Data:")
        print(f"  Accelerometer: {imu_data.get('accelerometer')}")
        print(f"  Gyroscope: {imu_data.get('gyroscope')}")
        print(f"  Magnetometer: {imu_data.get('magnetometer')}")

if __name__ == "__main__":
    sensor = SensorTester()
    
    # Get all sensors
    all_sensors = sensor.get_all_sensors()
    print(f"Available sensors: {list(all_sensors.keys())}")
    
    # Test IMU
    sensor.test_imu()
    
    # Monitor for 5 seconds
    sensor.monitor_sensors(5)
```

#### 3.4 Power Management (Port 9089)

##### Test with Python - Power Control
```python
import requests
import json
import time

class PowerTester:
    def __init__(self, base_url="http://localhost:9089"):
        self.base_url = base_url
    
    def get_power_status(self):
        """Get all power rail status"""
        response = requests.get(f"{self.base_url}/power/status")
        return response.json()
    
    def set_rail_voltage(self, rail, voltage):
        """Set voltage for a power rail"""
        data = {"voltage": voltage}
        response = requests.post(
            f"{self.base_url}/power/rail/{rail}/voltage",
            json=data
        )
        return response.json()
    
    def enable_rail(self, rail, enabled=True):
        """Enable/disable power rail"""
        data = {"enabled": enabled}
        response = requests.post(
            f"{self.base_url}/power/rail/{rail}/enable",
            json=data
        )
        return response.json()
    
    def test_power_sequence(self):
        """Test power-up sequence"""
        print("⚡ Testing power sequence...")
        
        rails = ["3V3", "5V", "12V"]
        
        # Power down all rails
        for rail in rails:
            self.enable_rail(rail, False)
            print(f"  {rail}: OFF")
            time.sleep(0.5)
        
        # Power up in sequence
        print("\n  Power-up sequence:")
        for rail in rails:
            self.enable_rail(rail, True)
            print(f"  {rail}: ON")
            time.sleep(1)
        
        # Check final status
        status = self.get_power_status()
        print(f"\n  Final status: {json.dumps(status, indent=2)}")
    
    def monitor_power(self, duration=10):
        """Monitor power consumption"""
        print(f"📊 Monitoring power for {duration} seconds...")
        start_time = time.time()
        
        while time.time() - start_time < duration:
            status = self.get_power_status()
            
            total_power = 0
            for rail, data in status.items():
                if isinstance(data, dict):
                    power = data.get('voltage', 0) * data.get('current', 0)
                    total_power += power
                    print(f"{rail}: {data.get('voltage')}V @ {data.get('current')}A = {power:.2f}W")
            
            print(f"Total Power: {total_power:.2f}W")
            print("-" * 40)
            time.sleep(2)

if __name__ == "__main__":
    power = PowerTester()
    
    # Get current status
    status = power.get_power_status()
    print(f"Power Rails: {list(status.keys())}")
    
    # Test power sequence
    power.test_power_sequence()
    
    # Monitor power
    power.monitor_power(6)
```

---

### 4. AUTOSAR Classic Container (Port 9081)

The AUTOSAR container can be tested by interacting with it directly or through its debug interface.

#### Test with Docker Exec
```bash
# Execute commands in the container
docker exec autosar-classic /workspace/examples/simple_ecu_x64

# Run development helper
docker exec autosar-classic /workspace/dev-helper.sh test
```

#### Test with Python - Container Interaction
```python
import subprocess
import json

class AutosarTester:
    def __init__(self, container_name="autosar-classic"):
        self.container = container_name
    
    def exec_command(self, command):
        """Execute command in container"""
        full_command = f"docker exec {self.container} {command}"
        result = subprocess.run(
            full_command,
            shell=True,
            capture_output=True,
            text=True
        )
        return result.stdout, result.stderr, result.returncode
    
    def build_example(self):
        """Build the example ECU"""
        print("🔨 Building AUTOSAR example...")
        stdout, stderr, code = self.exec_command(
            "cd /workspace/examples && make"
        )
        
        if code == 0:
            print("✅ Build successful")
        else:
            print(f"❌ Build failed: {stderr}")
        
        return code == 0
    
    def run_ecu(self, duration=5):
        """Run ECU for specified duration"""
        print(f"🚗 Running ECU for {duration} seconds...")
        
        # Start ECU in background
        import threading
        import time
        
        def run():
            self.exec_command("/workspace/examples/simple_ecu_x64")
        
        thread = threading.Thread(target=run)
        thread.daemon = True
        thread.start()
        
        time.sleep(duration)
        print("✅ ECU test completed")
    
    def check_can_interface(self):
        """Check if CAN interface is up"""
        stdout, stderr, code = self.exec_command("ip link show vcan0")
        
        if "vcan0" in stdout:
            print("✅ CAN interface (vcan0) is up")
            return True
        else:
            print("❌ CAN interface not found")
            return False
    
    def send_can_message(self, can_id="0x123", data="DEADBEEF"):
        """Send a CAN message"""
        command = f"cansend vcan0 {can_id}#{data}"
        stdout, stderr, code = self.exec_command(command)
        
        if code == 0:
            print(f"✅ CAN message sent: ID={can_id}, Data={data}")
        else:
            print(f"❌ Failed to send CAN message: {stderr}")

if __name__ == "__main__":
    autosar = AutosarTester()
    
    # Check CAN interface
    autosar.check_can_interface()
    
    # Build example
    if autosar.build_example():
        # Run ECU
        autosar.run_ecu(duration=3)
        
        # Send test CAN message
        autosar.send_can_message("0x456", "1122334455667788")
```

---

## 🧪 Integration Testing

### Complete System Test
```python
#!/usr/bin/env python3
"""
Complete integration test for all containers
"""

import requests
import time
import json
import subprocess

class SystemIntegrationTest:
    def __init__(self):
        self.results = {}
    
    def test_service(self, name, url, expected_status=200):
        """Test if a service is accessible"""
        try:
            response = requests.get(url, timeout=5)
            success = response.status_code == expected_status
            self.results[name] = "✅ PASS" if success else f"❌ FAIL (Status: {response.status_code})"
            return success
        except Exception as e:
            self.results[name] = f"❌ FAIL ({str(e)})"
            return False
    
    def run_all_tests(self):
        """Run all integration tests"""
        print("🧪 Starting Integration Tests...\n")
        
        # Test all web services
        services = [
            ("Dashboard", "http://localhost:9080"),
            ("CAN Monitor", "http://localhost:9082"),
            ("GPIO Control", "http://localhost:9084/gpio/status"),
            ("I2C Simulator", "http://localhost:9085"),
            ("Sensor Dashboard", "http://localhost:9086"),
            ("Wireless", "http://localhost:9087"),
            ("Serial/Analog", "http://localhost:9088"),
            ("Power Management", "http://localhost:9089"),
        ]
        
        for name, url in services:
            print(f"Testing {name}...")
            self.test_service(name, url)
            time.sleep(0.5)
        
        # Test Docker containers
        print("\nChecking Docker containers...")
        result = subprocess.run(
            "docker ps --format 'table {{.Names}}\t{{.Status}}'",
            shell=True,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        
        # Print results
        print("\n📊 Test Results:")
        print("-" * 40)
        for service, status in self.results.items():
            print(f"{service:<20} {status}")
        
        # Overall status
        passed = sum(1 for s in self.results.values() if "PASS" in s)
        total = len(self.results)
        
        print("-" * 40)
        print(f"Total: {passed}/{total} tests passed")
        
        if passed == total:
            print("\n🎉 All tests passed! System is fully operational.")
        else:
            print("\n⚠️ Some tests failed. Check the services above.")

if __name__ == "__main__":
    tester = SystemIntegrationTest()
    tester.run_all_tests()
```

---

## 📝 Testing Checklist

### Pre-flight Check
```bash
# 1. Check Docker is running
docker version

# 2. Check all containers are up
docker-compose ps

# 3. Check port availability
netstat -an | grep -E "(9080|9081|9082|9083|9084|9085|9086|9087|9088|9089)"
```

### Quick Health Check
```bash
# Test all endpoints with curl
for port in 9080 9082 9084 9085 9086 9087 9088 9089; do
    echo "Testing port $port..."
    curl -s -o /dev/null -w "Port $port: %{http_code}\n" http://localhost:$port
done
```

### Performance Testing
```python
import concurrent.futures
import requests
import time

def stress_test_endpoint(url, requests_count=100):
    """Stress test an endpoint"""
    success = 0
    errors = 0
    
    start_time = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = []
        for _ in range(requests_count):
            futures.append(executor.submit(requests.get, url))
        
        for future in concurrent.futures.as_completed(futures):
            try:
                response = future.result()
                if response.status_code == 200:
                    success += 1
                else:
                    errors += 1
            except:
                errors += 1
    
    duration = time.time() - start_time
    
    print(f"Stress Test Results for {url}:")
    print(f"  Total Requests: {requests_count}")
    print(f"  Successful: {success}")
    print(f"  Failed: {errors}")
    print(f"  Duration: {duration:.2f}s")
    print(f"  Requests/sec: {requests_count/duration:.2f}")

# Run stress test
stress_test_endpoint("http://localhost:9084/gpio/status", 100)
```

---

## 🚀 Advanced Testing

### WebSocket Testing (Node.js)
```javascript
const WebSocket = require('ws');

// Connect to CAN simulator WebSocket (if implemented)
const ws = new WebSocket('ws://localhost:9082/ws');

ws.on('open', function open() {
    console.log('Connected to CAN WebSocket');
    
    // Send a test message
    ws.send(JSON.stringify({
        type: 'subscribe',
        filter: '0x7E0'
    }));
});

ws.on('message', function message(data) {
    const msg = JSON.parse(data);
    console.log('CAN Message:', msg);
});

ws.on('error', function error(err) {
    console.error('WebSocket error:', err);
});
```

### Automated Testing with Pytest
```python
# test_containers.py
import pytest
import requests

class TestContainers:
    
    @pytest.fixture(scope="class")
    def base_urls(self):
        return {
            'dashboard': 'http://localhost:9080',
            'can': 'http://localhost:9082',
            'gpio': 'http://localhost:9084',
            'i2c': 'http://localhost:9085',
            'sensors': 'http://localhost:9086',
            'power': 'http://localhost:9089'
        }
    
    def test_dashboard_accessible(self, base_urls):
        response = requests.get(base_urls['dashboard'])
        assert response.status_code == 200
    
    def test_gpio_status(self, base_urls):
        response = requests.get(f"{base_urls['gpio']}/gpio/status")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 40  # 40 GPIO pins
    
    def test_can_api(self, base_urls):
        response = requests.get(f"{base_urls['can']}/api/status")
        assert response.status_code == 200
        data = response.json()
        assert 'connected' in data
    
    @pytest.mark.parametrize("pin", [1, 7, 18, 40])
    def test_gpio_pins(self, base_urls, pin):
        response = requests.get(f"{base_urls['gpio']}/gpio/{pin}/value")
        assert response.status_code == 200

# Run with: pytest test_containers.py -v
```

---

## 💡 Tips

1. **Use Python** for complex testing scenarios and automation
2. **Use curl** for quick command-line checks
3. **Use Postman** for interactive API exploration
4. **Save test scripts** in `workspace/tests/` for reuse
5. **Monitor logs** with `docker-compose logs -f [service]`
6. **Check container health** with `docker ps`

## 🎯 Next Steps

1. Create automated test suite
2. Set up CI/CD pipeline with these tests
3. Add performance benchmarks
4. Create load testing scenarios
5. Document expected responses for each endpoint

---

**Remember:** These are HTTP/REST APIs running in Docker containers. You can test them from any language that supports HTTP requests!
