#!/usr/bin/env python3
"""
Hardware Web Interface - Central control for all hardware simulation
"""

from flask import Flask, render_template_string, jsonify
import requests

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Hardware Simulator Control</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .header {
            background: white;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            text-align: center;
        }
        h1 {
            color: #2d3748;
            margin: 0;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }
        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        .card h3 {
            color: #4a5568;
            margin-top: 0;
        }
        .status {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 5px;
            font-size: 0.9em;
            margin: 5px 0;
        }
        .status.online {
            background: #d4edda;
            color: #155724;
        }
        .status.offline {
            background: #f8d7da;
            color: #721c24;
        }
        .btn {
            display: inline-block;
            padding: 10px 20px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            margin: 5px;
        }
        .btn:hover {
            background: #5a67d8;
        }
        .metric {
            display: flex;
            justify-content: space-between;
            padding: 10px;
            background: #f7fafc;
            border-radius: 5px;
            margin: 5px 0;
        }
        .metric-label {
            color: #718096;
        }
        .metric-value {
            font-weight: bold;
            color: #2d3748;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔧 Hardware Simulator Control Panel</h1>
            <p>Virtual hardware interfaces for pre-hardware testing</p>
        </div>
        
        <div class="grid">
            <div class="card">
                <h3>🔌 GPIO Controller</h3>
                <div class="status online">40 Pins Available</div>
                <div class="metric">
                    <span class="metric-label">Active Pins:</span>
                    <span class="metric-value" id="gpio-active">0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">PWM Channels:</span>
                    <span class="metric-value">4</span>
                </div>
                <a href="http://localhost:8081" class="btn">Open GPIO Control</a>
            </div>
            
            <div class="card">
                <h3>🔗 I2C Bus</h3>
                <div class="status online">5 Devices Connected</div>
                <div class="metric">
                    <span class="metric-label">Temperature:</span>
                    <span class="metric-value" id="i2c-temp">25.5°C</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Pressure:</span>
                    <span class="metric-value" id="i2c-pressure">1013 hPa</span>
                </div>
                <a href="http://localhost:8082" class="btn">Open I2C Control</a>
            </div>
            
            <div class="card">
                <h3>📡 UART Ports</h3>
                <div class="status online">4 Virtual Ports</div>
                <div class="metric">
                    <span class="metric-label">/dev/ttyV0:</span>
                    <span class="metric-value">Connected</span>
                </div>
                <div class="metric">
                    <span class="metric-label">/dev/ttyV2:</span>
                    <span class="metric-value">Connected</span>
                </div>
                <a href="#" class="btn">Configure UART</a>
            </div>
            
            <div class="card">
                <h3>🌡️ Sensors</h3>
                <div class="status online">13 Sensors Active</div>
                <div class="metric">
                    <span class="metric-label">Temperature:</span>
                    <span class="metric-value" id="sensor-temp">25.0°C</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Humidity:</span>
                    <span class="metric-value" id="sensor-humid">65%</span>
                </div>
                <a href="http://localhost:8083" class="btn">Open Dashboard</a>
            </div>
            
            <div class="card">
                <h3>⚡ Power Management</h3>
                <div class="status online">Normal Mode</div>
                <div class="metric">
                    <span class="metric-label">Battery:</span>
                    <span class="metric-value">3.7V</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Current:</span>
                    <span class="metric-value">0.5A</span>
                </div>
                <a href="#" class="btn">Power Settings</a>
            </div>
            
            <div class="card">
                <h3>💾 Flash Memory</h3>
                <div class="status online">32KB Available</div>
                <div class="metric">
                    <span class="metric-label">Used:</span>
                    <span class="metric-value">2.4KB</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Wear Level:</span>
                    <span class="metric-value">0.1%</span>
                </div>
                <a href="#" class="btn">Memory Map</a>
            </div>
        </div>
    </div>
    
    <script>
        function updateStatus() {
            // Update sensor values
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    // Update displayed values
                    if (data.sensors) {
                        document.getElementById('sensor-temp').textContent = data.sensors.temperature + '°C';
                        document.getElementById('sensor-humid').textContent = data.sensors.humidity + '%';
                    }
                });
        }
        
        // Update every 2 seconds
        setInterval(updateStatus, 2000);
        updateStatus();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/status')
def get_status():
    status = {
        'gpio': {'active_pins': 5, 'pwm_channels': 2},
        'i2c': {'devices': 5, 'temperature': 25.5, 'pressure': 1013.25},
        'uart': {'ports': 4, 'active': 2},
        'sensors': {'temperature': 25.0, 'humidity': 65.0},
        'power': {'voltage': 3.7, 'current': 0.5},
        'flash': {'total': 32768, 'used': 2457, 'wear': 0.1}
    }
    return jsonify(status)

if __name__ == '__main__':
    print("🔧 Hardware Web Interface started on port 8081")
    app.run(host='0.0.0.0', port=8081, debug=False)
