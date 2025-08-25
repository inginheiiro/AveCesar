#!/usr/bin/env python3
"""
I2C Device Simulator - Virtual I2C devices (sensors, EEPROMs, etc.)
"""

import time
import random
import json
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Virtual I2C bus with devices
i2c_devices = {
    0x48: {  # Temperature sensor (LM75 compatible)
        'type': 'temperature',
        'name': 'LM75',
        'registers': {
            0x00: 0x1950,  # Temperature register (25.5°C)
            0x01: 0x5000,  # Configuration
            0x02: 0x5000,  # T_hyst
            0x03: 0x5000   # T_os
        }
    },
    0x50: {  # EEPROM (24C256 compatible)
        'type': 'eeprom',
        'name': '24C256',
        'memory': bytearray(32768),  # 32KB
        'address_pointer': 0
    },
    0x68: {  # RTC (DS3231 compatible)
        'type': 'rtc',
        'name': 'DS3231',
        'registers': {
            0x00: 0x00,  # Seconds
            0x01: 0x00,  # Minutes
            0x02: 0x00,  # Hours
            0x03: 0x01,  # Day
            0x04: 0x01,  # Date
            0x05: 0x01,  # Month
            0x06: 0x24   # Year
        }
    },
    0x76: {  # Pressure sensor (BMP280 compatible)
        'type': 'pressure',
        'name': 'BMP280',
        'registers': {
            0xD0: 0x58,  # Chip ID
            0xF4: 0x00,  # Control
            0xF7: 0x8000,  # Pressure MSB
            0xF8: 0x00,  # Pressure LSB
            0xF9: 0x00,  # Pressure XLSB
            0xFA: 0x8000,  # Temperature MSB
            0xFB: 0x00,  # Temperature LSB
            0xFC: 0x00   # Temperature XLSB
        }
    },
    0x1E: {  # Magnetometer (HMC5883L compatible)
        'type': 'magnetometer',
        'name': 'HMC5883L',
        'registers': {
            0x00: 0x10,  # Config A
            0x01: 0x20,  # Config B
            0x02: 0x00,  # Mode
            0x03: 0x00,  # X MSB
            0x04: 0x00,  # X LSB
            0x05: 0x00,  # Z MSB
            0x06: 0x00,  # Z LSB
            0x07: 0x00,  # Y MSB
            0x08: 0x00,  # Y LSB
            0x09: 0x03,  # Status
            0x0A: 0x48,  # ID A
            0x0B: 0x34,  # ID B
            0x0C: 0x33   # ID C
        }
    }
}

# Simulated sensor data
sensor_data = {
    'temperature': 25.5,
    'pressure': 1013.25,
    'humidity': 65.0,
    'magnetic_x': 0.0,
    'magnetic_y': 0.0,
    'magnetic_z': 0.0
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>I2C Device Simulator</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .device-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }
        .device-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        .device-header {
            font-weight: bold;
            color: #4a5568;
            margin-bottom: 10px;
        }
        .device-address {
            color: #667eea;
            font-family: monospace;
            font-size: 1.2em;
        }
        .register {
            padding: 5px;
            margin: 5px 0;
            background: #f7fafc;
            border-radius: 5px;
            font-family: monospace;
        }
        button {
            padding: 8px 16px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            margin: 5px;
        }
        button:hover { background: #5a67d8; }
        .value-display {
            font-size: 1.5em;
            color: #2d3748;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔗 I2C Device Simulator</h1>
            <p>Virtual I2C devices for testing communication protocols</p>
        </div>
        
        <div class="device-grid">
            <div class="device-card">
                <div class="device-header">Temperature Sensor (LM75)</div>
                <div class="device-address">Address: 0x48</div>
                <div class="value-display" id="temp-value">25.5°C</div>
                <button onclick="readDevice('0x48')">Read Temperature</button>
                <button onclick="setTemp()">Set Random Temp</button>
            </div>
            
            <div class="device-card">
                <div class="device-header">EEPROM (24C256)</div>
                <div class="device-address">Address: 0x50</div>
                <div class="value-display">32KB Memory</div>
                <input type="text" id="eeprom-data" placeholder="Data to write">
                <button onclick="writeEEPROM()">Write</button>
                <button onclick="readEEPROM()">Read</button>
                <div id="eeprom-result"></div>
            </div>
            
            <div class="device-card">
                <div class="device-header">RTC (DS3231)</div>
                <div class="device-address">Address: 0x68</div>
                <div class="value-display" id="rtc-time">00:00:00</div>
                <button onclick="readRTC()">Read Time</button>
            </div>
            
            <div class="device-card">
                <div class="device-header">Pressure Sensor (BMP280)</div>
                <div class="device-address">Address: 0x76</div>
                <div class="value-display" id="pressure-value">1013.25 hPa</div>
                <button onclick="readPressure()">Read Pressure</button>
            </div>
        </div>
        
        <div class="header" style="margin-top: 20px;">
            <h3>Detected I2C Devices</h3>
            <div id="device-list"></div>
            <button onclick="scanBus()">Scan I2C Bus</button>
        </div>
    </div>
    
    <script>
        function scanBus() {
            fetch('/i2c/scan')
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(data => {
                    const list = document.getElementById('device-list');
                    if (data && data.length > 0) {
                        list.innerHTML = data.map(d => 
                            `<div class="register">${d.name} @ ${d.address}</div>`
                        ).join('');
                    } else {
                        list.innerHTML = '<div class="register">No devices found</div>';
                    }
                })
                .catch(error => {
                    console.error('Error scanning I2C bus:', error);
                    const list = document.getElementById('device-list');
                    list.innerHTML = '<div style="color: red;">Error scanning bus</div>';
                });
        }
        
        function readDevice(address) {
            fetch(`/i2c/${address}/read`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({register: 0, length: 2})
            })
            .then(response => response.json())
            .then(data => {
                if (address === '0x48') {
                    const temp = ((data.data[0] << 8) | data.data[1]) >> 5;
                    document.getElementById('temp-value').textContent = (temp * 0.125).toFixed(1) + '°C';
                }
            });
        }
        
        function setTemp() {
            const temp = (Math.random() * 50 - 10).toFixed(1);
            fetch('/i2c/sensor/temperature', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({value: temp})
            }).then(() => {
                document.getElementById('temp-value').textContent = temp + '°C';
            });
        }
        
        function readRTC() {
            const now = new Date();
            document.getElementById('rtc-time').textContent = 
                now.toLocaleTimeString();
        }
        
        function readPressure() {
            fetch(`/i2c/0x76/read`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({register: 0xF7, length: 3})
            }).then(() => {
                const pressure = 900 + Math.random() * 200;
                document.getElementById('pressure-value').textContent = 
                    pressure.toFixed(2) + ' hPa';
            });
        }
        
        function writeEEPROM() {
            const data = document.getElementById('eeprom-data').value;
            fetch('/i2c/0x50/write', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({register: 0, data: data.split('').map(c => c.charCodeAt(0))})
            }).then(() => {
                document.getElementById('eeprom-result').innerHTML = 
                    '<div style="color: green;">Written: ' + data + '</div>';
            });
        }
        
        function readEEPROM() {
            fetch('/i2c/0x50/read', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({register: 0, length: 10})
            })
            .then(response => response.json())
            .then(data => {
                const text = data.data.map(b => String.fromCharCode(b)).join('');
                document.getElementById('eeprom-result').innerHTML = 
                    '<div style="color: blue;">Read: ' + text + '</div>';
            });
        }
        
        // Auto-refresh
        setInterval(() => {
            readRTC();
        }, 1000);
        
        // Initial scan
        scanBus();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/i2c/scan')
def i2c_scan():
    """Scan I2C bus for devices"""
    devices = []
    for addr in i2c_devices.keys():
        devices.append({
            'address': hex(addr),
            'type': i2c_devices[addr]['type'],
            'name': i2c_devices[addr]['name']
        })
    return jsonify(devices)

@app.route('/i2c/<address>/read', methods=['POST'])
def i2c_read(address):
    """Read from I2C device"""
    addr = int(address, 16) if address.startswith('0x') else int(address)
    
    if addr not in i2c_devices:
        return jsonify({'error': 'Device not found'}), 404
    
    device = i2c_devices[addr]
    data = request.json
    register = data.get('register', 0)
    length = data.get('length', 1)
    
    if device['type'] == 'eeprom':
        # EEPROM read
        start = device['address_pointer']
        end = min(start + length, len(device['memory']))
        result = list(device['memory'][start:end])
        device['address_pointer'] = end
    elif 'registers' in device:
        # Register-based device
        result = []
        for i in range(length):
            reg = register + i
            if reg in device['registers']:
                value = device['registers'][reg]
                if device['type'] == 'temperature' and reg == 0x00:
                    # Update temperature reading
                    temp = sensor_data['temperature']
                    value = int(temp * 256)  # Convert to fixed point
                    device['registers'][reg] = value
                result.append(value)
            else:
                result.append(0)
    else:
        result = [0] * length
    
    return jsonify({
        'device': device['name'],
        'register': register,
        'data': result,
        'hex': [hex(x) for x in result]
    })

@app.route('/i2c/<address>/write', methods=['POST'])
def i2c_write(address):
    """Write to I2C device"""
    addr = int(address, 16) if address.startswith('0x') else int(address)
    
    if addr not in i2c_devices:
        return jsonify({'error': 'Device not found'}), 404
    
    device = i2c_devices[addr]
    data = request.json
    register = data.get('register', 0)
    values = data.get('data', [])
    
    if device['type'] == 'eeprom':
        # EEPROM write
        device['address_pointer'] = register
        for i, value in enumerate(values):
            if device['address_pointer'] + i < len(device['memory']):
                device['memory'][device['address_pointer'] + i] = value
        device['address_pointer'] += len(values)
    elif 'registers' in device:
        # Register-based device
        for i, value in enumerate(values):
            reg = register + i
            if reg in device['registers']:
                device['registers'][reg] = value
    
    print(f"I2C Write: Device {device['name']} @ {hex(addr)}, Reg {hex(register)}, Data {values}")
    
    return jsonify({
        'device': device['name'],
        'register': register,
        'written': len(values),
        'success': True
    })

@app.route('/i2c/sensor/<sensor_type>', methods=['POST'])
def set_sensor_value(sensor_type):
    """Set simulated sensor value"""
    data = request.json
    value = data.get('value', 0)
    
    if sensor_type in sensor_data:
        sensor_data[sensor_type] = float(value)
        print(f"Sensor {sensor_type} set to {value}")
        return jsonify({'success': True})
    
    return jsonify({'error': 'Unknown sensor type'}), 400

if __name__ == '__main__':
    print("🔌 I2C Device Simulator started on port 8082")
    print(f"   Devices: {list(hex(addr) for addr in i2c_devices.keys())}")
    app.run(host='0.0.0.0', port=8082, debug=False)
