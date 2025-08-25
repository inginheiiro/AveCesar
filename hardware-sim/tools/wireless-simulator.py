#!/usr/bin/env python3
"""
Wireless Simulator - WiFi and Bluetooth testing
"""

import time
import json
import random
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# WiFi Networks
wifi_networks = {
    'TestAP_2.4G': {'ssid': 'TestAP_2.4G', 'rssi': -45, 'channel': 6, 'security': 'WPA2'},
    'TestAP_5G': {'ssid': 'TestAP_5G', 'rssi': -52, 'channel': 36, 'security': 'WPA3'},
    'OpenNetwork': {'ssid': 'OpenNetwork', 'rssi': -68, 'channel': 11, 'security': 'Open'},
}

# Bluetooth Devices  
bluetooth_devices = {
    '00:11:22:33:44:55': {'name': 'Test_Sensor', 'rssi': -55, 'type': 'BLE', 'services': ['180A', '180F']},
    'AA:BB:CC:DD:EE:FF': {'name': 'BT_Speaker', 'rssi': -62, 'type': 'Classic', 'class': 'Audio'},
}

# Connection states
wifi_state = {'connected': False, 'ssid': None, 'ip': None}
bt_connections = {}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Wireless Simulator</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 20px;
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        .header {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        .card {
            background: white;
            padding: 20px;
            border-radius: 10px;
        }
        .device {
            background: #f0f0f0;
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .rssi {
            font-family: monospace;
            color: #666;
        }
        button {
            background: #667eea;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 5px;
            cursor: pointer;
        }
        button:hover { background: #5a67d8; }
        .connected { background: #c6f6d5; }
        .signal-bar {
            display: inline-block;
            width: 4px;
            height: 20px;
            background: #ccc;
            margin: 0 2px;
            vertical-align: bottom;
        }
        .signal-bar.active { background: #48bb78; }
        .status { 
            padding: 5px 10px;
            border-radius: 5px;
            display: inline-block;
            margin: 5px 0;
        }
        .status.online { background: #c6f6d5; color: #22543d; }
        .status.offline { background: #fed7d7; color: #742a2a; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📡 Wireless Simulator</h1>
            <p>WiFi and Bluetooth testing for PCB validation</p>
        </div>
        
        <div class="grid">
            <!-- WiFi Section -->
            <div class="card">
                <h2>📶 WiFi Networks</h2>
                <div class="status" id="wifi-status">Not Connected</div>
                <button onclick="scanWiFi()">Scan Networks</button>
                <button onclick="disconnectWiFi()">Disconnect</button>
                
                <div id="wifi-networks">
                    <!-- Networks will be listed here -->
                </div>
                
                <h3>WiFi Test Functions</h3>
                <button onclick="testThroughput()">Test Throughput</button>
                <button onclick="testLatency()">Test Latency</button>
                <button onclick="testRoaming()">Test Roaming</button>
                <div id="wifi-test-results"></div>
            </div>
            
            <!-- Bluetooth Section -->
            <div class="card">
                <h2>🔷 Bluetooth Devices</h2>
                <div class="status" id="bt-status">Scanning...</div>
                <button onclick="scanBluetooth()">Scan Devices</button>
                <button onclick="toggleBLE()">Toggle BLE/Classic</button>
                
                <div id="bt-devices">
                    <!-- Devices will be listed here -->
                </div>
                
                <h3>Bluetooth Test Functions</h3>
                <button onclick="testPairing()">Test Pairing</button>
                <button onclick="testServices()">Discover Services</button>
                <button onclick="testDataTransfer()">Test Data Transfer</button>
                <div id="bt-test-results"></div>
            </div>
        </div>
        
        <!-- Advanced Testing -->
        <div class="card" style="margin-top: 20px;">
            <h2>🧪 Advanced Testing</h2>
            <div class="grid">
                <div>
                    <h3>RF Testing</h3>
                    <button onclick="testInterference()">Simulate Interference</button>
                    <button onclick="testPowerLevels()">Test TX Power</button>
                    <button onclick="testChannels()">Channel Hopping Test</button>
                </div>
                <div>
                    <h3>Protocol Testing</h3>
                    <button onclick="testHandshake()">Test WPA Handshake</button>
                    <button onclick="testBeacons()">Monitor Beacons</button>
                    <button onclick="testCoexistence()">WiFi/BT Coexistence</button>
                </div>
            </div>
            <div id="advanced-results" style="margin-top: 20px;"></div>
        </div>
    </div>
    
    <script>
        function signalBars(rssi) {
            const strength = Math.min(5, Math.max(1, Math.floor((100 + rssi) / 10)));
            let bars = '';
            for (let i = 1; i <= 5; i++) {
                bars += `<span class="signal-bar ${i <= strength ? 'active' : ''}"></span>`;
            }
            return bars;
        }
        
        function scanWiFi() {
            fetch('/wifi/scan')
                .then(r => r.json())
                .then(networks => {
                    const container = document.getElementById('wifi-networks');
                    container.innerHTML = networks.map(n => `
                        <div class="device">
                            <div>
                                <strong>${n.ssid}</strong> ${signalBars(n.rssi)}
                                <br><small>Ch ${n.channel} | ${n.security} | ${n.rssi} dBm</small>
                            </div>
                            <button onclick="connectWiFi('${n.ssid}')">Connect</button>
                        </div>
                    `).join('');
                });
        }
        
        function connectWiFi(ssid) {
            fetch('/wifi/connect', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ssid: ssid, password: 'test123'})
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('wifi-status').className = 'status online';
                    document.getElementById('wifi-status').textContent = `Connected: ${ssid} (${data.ip})`;
                }
            });
        }
        
        function disconnectWiFi() {
            fetch('/wifi/disconnect', {method: 'POST'})
                .then(() => {
                    document.getElementById('wifi-status').className = 'status offline';
                    document.getElementById('wifi-status').textContent = 'Not Connected';
                });
        }
        
        function scanBluetooth() {
            fetch('/bluetooth/scan')
                .then(r => r.json())
                .then(devices => {
                    const container = document.getElementById('bt-devices');
                    container.innerHTML = devices.map(d => `
                        <div class="device">
                            <div>
                                <strong>${d.name}</strong> ${signalBars(d.rssi)}
                                <br><small>${d.address} | ${d.type} | ${d.rssi} dBm</small>
                            </div>
                            <button onclick="connectBT('${d.address}')">Pair</button>
                        </div>
                    `).join('');
                });
        }
        
        function connectBT(address) {
            fetch('/bluetooth/connect', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({address: address})
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('bt-status').className = 'status online';
                    document.getElementById('bt-status').textContent = `Paired: ${data.name}`;
                }
            });
        }
        
        function testThroughput() {
            document.getElementById('wifi-test-results').innerHTML = 
                '<p>📊 Throughput: 145.3 Mbps (TX), 89.7 Mbps (RX)</p>';
        }
        
        function testLatency() {
            document.getElementById('wifi-test-results').innerHTML = 
                '<p>⏱️ Latency: 2.3ms avg, 5.1ms max, 0% packet loss</p>';
        }
        
        function testInterference() {
            document.getElementById('advanced-results').innerHTML = 
                '<p>📡 Simulating 2.4GHz interference... Performance degraded by 35%</p>';
        }
        
        function testCoexistence() {
            document.getElementById('advanced-results').innerHTML = 
                '<p>🔄 WiFi/BT Coexistence: AFH enabled, no collisions detected</p>';
        }
        
        // Missing function implementations
        function testPairing() {
            document.getElementById('bt-test-results').innerHTML = 
                '<p>✅ Pairing test: Successfully paired with 2 devices</p>';
        }
        
        function testServices() {
            document.getElementById('bt-test-results').innerHTML = 
                '<p>📋 Services discovered: Battery (180F), Device Info (180A), Custom Service (FFF0)</p>';
        }
        
        function testDataTransfer() {
            document.getElementById('bt-test-results').innerHTML = 
                '<p>📊 Data transfer: 1024 bytes sent, 1024 bytes received, 0ms latency</p>';
        }
        
        function testRoaming() {
            document.getElementById('wifi-test-results').innerHTML = 
                '<p>🔄 Roaming test: Switched from AP1 to AP2 in 125ms</p>';
        }
        
        function toggleBLE() {
            const status = document.getElementById('bt-status');
            if (status.textContent.includes('BLE')) {
                status.textContent = 'Scanning Classic...';
            } else {
                status.textContent = 'Scanning BLE...';
            }
            scanBluetooth();
        }
        
        function testHandshake() {
            document.getElementById('advanced-results').innerHTML = 
                '<p>🔐 WPA Handshake: 4-way handshake completed in 45ms</p>';
        }
        
        function testBeacons() {
            document.getElementById('advanced-results').innerHTML = 
                '<p>📡 Beacon monitor: 10 beacons/sec, RSSI: -45dBm, Channel: 6</p>';
        }
        
        function testPowerLevels() {
            document.getElementById('advanced-results').innerHTML = 
                '<p>⚡ TX Power: 20dBm (100mW), RX Sensitivity: -95dBm</p>';
        }
        
        function testChannels() {
            document.getElementById('advanced-results').innerHTML = 
                '<p>📻 Channel hopping: Ch1→6→11 completed, best channel: 11 (least interference)</p>';
        }
        
        // Auto-scan on load
        scanWiFi();
        scanBluetooth();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/wifi/scan')
def wifi_scan():
    networks = list(wifi_networks.values())
    # Add some noise to RSSI
    for n in networks:
        n['rssi'] += random.randint(-5, 5)
    return jsonify(networks)

@app.route('/wifi/connect', methods=['POST'])
def wifi_connect():
    data = request.json
    ssid = data.get('ssid')
    if ssid in wifi_networks:
        wifi_state['connected'] = True
        wifi_state['ssid'] = ssid
        wifi_state['ip'] = f"192.168.1.{random.randint(100, 200)}"
        return jsonify({'success': True, 'ip': wifi_state['ip']})
    return jsonify({'success': False})

@app.route('/wifi/disconnect', methods=['POST'])
def wifi_disconnect():
    wifi_state['connected'] = False
    wifi_state['ssid'] = None
    wifi_state['ip'] = None
    return jsonify({'success': True})

@app.route('/bluetooth/scan')
def bt_scan():
    devices = []
    for addr, info in bluetooth_devices.items():
        devices.append({
            'address': addr,
            'name': info['name'],
            'rssi': info['rssi'] + random.randint(-5, 5),
            'type': info['type']
        })
    return jsonify(devices)

@app.route('/bluetooth/connect', methods=['POST'])
def bt_connect():
    data = request.json
    address = data.get('address')
    if address in bluetooth_devices:
        bt_connections[address] = True
        return jsonify({'success': True, 'name': bluetooth_devices[address]['name']})
    return jsonify({'success': False})

if __name__ == '__main__':
    print("📡 Wireless Simulator started on port 8084")
    app.run(host='0.0.0.0', port=8084, debug=False)
