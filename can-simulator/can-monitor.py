#!/usr/bin/env python3
"""
Simple CAN Network Monitor Web Interface
Simulated version for development environments
"""

from flask import Flask, render_template_string, request, jsonify
import threading
import time
import json
import random
from datetime import datetime

app = Flask(__name__)

# Global variables
can_messages = []
is_monitoring = False
message_counter = 0

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>🚗 AUTOSAR CAN Monitor</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { 
            max-width: 1400px; 
            margin: 0 auto; 
        }
        .header { 
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 30px;
            border-radius: 20px;
            margin-bottom: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }
        .header h1 {
            color: #2d3748;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .header p {
            color: #718096;
            font-size: 1.1em;
        }
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        @media (max-width: 768px) {
            .grid { grid-template-columns: 1fr; }
        }
        .card { 
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        .card h3 {
            color: #2d3748;
            margin-bottom: 20px;
            font-size: 1.3em;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .status {
            padding: 12px 20px;
            border-radius: 10px;
            font-weight: 600;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 20px;
        }
        .status.connected {
            background: linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%);
            color: #0f5132;
        }
        .status.disconnected {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: #842029;
        }
        .btn {
            padding: 12px 24px;
            margin: 5px;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: 600;
            font-size: 1em;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0,0,0,0.15);
        }
        .btn-primary { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .btn-success { 
            background: linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%);
            color: #0f5132;
        }
        .btn-danger { 
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
        }
        .btn-warning { 
            background: linear-gradient(135deg, #f6d365 0%, #fda085 100%);
            color: #664d03;
        }
        .input-group {
            margin: 15px 0;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        .input-group label {
            font-weight: 600;
            color: #4a5568;
            min-width: 80px;
        }
        .input-group input {
            flex: 1;
            padding: 10px 15px;
            border: 2px solid #e2e8f0;
            border-radius: 10px;
            font-size: 1em;
            transition: border-color 0.3s;
        }
        .input-group input:focus {
            outline: none;
            border-color: #667eea;
        }
        .messages-container {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            max-height: 500px;
            overflow-y: auto;
        }
        .message {
            background: white;
            padding: 12px 15px;
            margin-bottom: 10px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            display: flex;
            align-items: center;
            gap: 15px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
            transition: transform 0.2s;
        }
        .message:hover {
            transform: translateX(5px);
        }
        .message .timestamp {
            color: #718096;
            font-size: 0.9em;
        }
        .message .id {
            color: #667eea;
            font-weight: bold;
        }
        .message .data {
            color: #2d3748;
            font-weight: 600;
        }
        .message.tx {
            border-left: 4px solid #84fab0;
        }
        .message.rx {
            border-left: 4px solid #667eea;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        .stat-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }
        .stat-box .value {
            font-size: 2em;
            font-weight: bold;
        }
        .stat-box .label {
            font-size: 0.9em;
            opacity: 0.9;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚗 AUTOSAR CAN Network Monitor</h1>
            <p>Real-time CAN message monitoring and injection for AUTOSAR development</p>
        </div>
        
        <div class="grid">
            <div class="card">
                <h3>🔧 Network Controls</h3>
                <div id="status" class="status disconnected">
                    <span>❌</span> Disconnected from CAN Network
                </div>
                
                <div>
                    <button id="connectBtn" class="btn btn-success" onclick="toggleConnection()">
                        Connect to CAN
                    </button>
                    <button class="btn btn-danger" onclick="disconnectCAN()">
                        Disconnect
                    </button>
                    <button class="btn btn-warning" onclick="clearMessages()">
                        Clear Messages
                    </button>
                </div>
            </div>
            
            <div class="card">
                <h3>📤 Send CAN Message</h3>
                <div class="input-group">
                    <label>CAN ID:</label>
                    <input type="text" id="canId" placeholder="0x123" value="0x123">
                </div>
                <div class="input-group">
                    <label>Data:</label>
                    <input type="text" id="canData" placeholder="DEADBEEF12345678" value="DEADBEEF">
                </div>
                <button class="btn btn-primary" onclick="sendMessage()">
                    Send Message
                </button>
            </div>
        </div>
        
        <div class="card">
            <h3>📊 CAN Messages <span id="messageCount">(0)</span></h3>
            <div class="stats">
                <div class="stat-box">
                    <div class="value" id="totalMessages">0</div>
                    <div class="label">Total Messages</div>
                </div>
                <div class="stat-box">
                    <div class="value" id="messagesPerSec">0</div>
                    <div class="label">Messages/sec</div>
                </div>
                <div class="stat-box">
                    <div class="value" id="busLoad">0%</div>
                    <div class="label">Bus Load</div>
                </div>
            </div>
            <div class="messages-container" id="messageLog"></div>
        </div>
    </div>

    <script>
        let isConnected = false;
        let messageCount = 0;
        let messagesPerSecond = 0;
        let simulationInterval = null;
        
        // Simulated CAN message types
        const messageTypes = [
            { id: '0x7E0', name: 'Engine RPM', period: 100 },
            { id: '0x7E1', name: 'Coolant Temp', period: 500 },
            { id: '0x7E2', name: 'Vehicle Speed', period: 50 },
            { id: '0x7DF', name: 'Diagnostics', period: 1000 },
            { id: '0x123', name: 'Custom Data', period: 200 },
            { id: '0x456', name: 'ABS Status', period: 150 },
            { id: '0x789', name: 'Airbag Status', period: 300 }
        ];
        
        function toggleConnection() {
            if (!isConnected) {
                connectCAN();
            } else {
                disconnectCAN();
            }
        }
        
        function connectCAN() {
            isConnected = true;
            updateStatus(true);
            startSimulation();
            document.getElementById('connectBtn').textContent = 'Connected';
            document.getElementById('connectBtn').className = 'btn btn-success';
        }
        
        function disconnectCAN() {
            isConnected = false;
            updateStatus(false);
            stopSimulation();
            document.getElementById('connectBtn').textContent = 'Connect to CAN';
            document.getElementById('connectBtn').className = 'btn btn-success';
        }
        
        function startSimulation() {
            let lastTime = {};
            messageTypes.forEach(msg => {
                lastTime[msg.id] = Date.now();
            });
            
            simulationInterval = setInterval(() => {
                if (!isConnected) return;
                
                const now = Date.now();
                messageTypes.forEach(msg => {
                    if (now - lastTime[msg.id] >= msg.period) {
                        const data = generateRandomData();
                        addMessage({
                            timestamp: new Date().toISOString(),
                            direction: 'rx',
                            id: msg.id,
                            dlc: 8,
                            data: data,
                            name: msg.name
                        });
                        lastTime[msg.id] = now;
                    }
                });
                
                // Update stats
                updateStats();
            }, 10);
        }
        
        function stopSimulation() {
            if (simulationInterval) {
                clearInterval(simulationInterval);
                simulationInterval = null;
            }
        }
        
        function generateRandomData() {
            let data = '';
            for (let i = 0; i < 8; i++) {
                data += Math.floor(Math.random() * 256).toString(16).padStart(2, '0').toUpperCase();
            }
            return data;
        }
        
        function sendMessage() {
            if (!isConnected) {
                alert('Please connect to CAN network first!');
                return;
            }
            
            const canId = document.getElementById('canId').value;
            const canData = document.getElementById('canData').value.padEnd(16, '0').substring(0, 16);
            
            addMessage({
                timestamp: new Date().toISOString(),
                direction: 'tx',
                id: canId,
                dlc: canData.length / 2,
                data: canData.toUpperCase(),
                name: 'User Message'
            });
        }
        
        function clearMessages() {
            document.getElementById('messageLog').innerHTML = '';
            messageCount = 0;
            document.getElementById('messageCount').textContent = '(0)';
            document.getElementById('totalMessages').textContent = '0';
        }
        
        function addMessage(data) {
            const log = document.getElementById('messageLog');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + data.direction;
            
            const timestamp = new Date(data.timestamp).toLocaleTimeString();
            const direction = data.direction === 'rx' ? '📥' : '📤';
            
            messageDiv.innerHTML = `
                <span class="timestamp">[${timestamp}]</span>
                <span>${direction}</span>
                <span class="id">${data.id}</span>
                <span>DLC: ${data.dlc}</span>
                <span class="data">${data.data}</span>
                <span style="color: #a0aec0; font-size: 0.9em;">${data.name || ''}</span>
            `;
            
            log.insertBefore(messageDiv, log.firstChild);
            
            // Keep only last 100 messages
            while (log.children.length > 100) {
                log.removeChild(log.lastChild);
            }
            
            messageCount++;
            document.getElementById('messageCount').textContent = `(${messageCount})`;
            document.getElementById('totalMessages').textContent = messageCount;
        }
        
        function updateStatus(connected) {
            const status = document.getElementById('status');
            if (connected) {
                status.className = 'status connected';
                status.innerHTML = '<span>✅</span> Connected to CAN Network';
            } else {
                status.className = 'status disconnected';
                status.innerHTML = '<span>❌</span> Disconnected from CAN Network';
            }
        }
        
        function updateStats() {
            // Simple message rate calculation
            messagesPerSecond = Math.floor(Math.random() * 50) + 100;
            document.getElementById('messagesPerSec').textContent = messagesPerSecond;
            
            // Simulated bus load
            const busLoad = Math.floor(Math.random() * 30) + 10;
            document.getElementById('busLoad').textContent = busLoad + '%';
        }
        
        // Auto-connect on page load
        window.onload = function() {
            setTimeout(connectCAN, 500);
        };
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/status')
def get_status():
    return jsonify({
        'connected': is_monitoring,
        'message_count': len(can_messages),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/messages')
def get_messages():
    return jsonify(can_messages[-100:])  # Return last 100 messages

if __name__ == '__main__':
    print("🚗 Starting CAN Monitor Web Interface (Simulation Mode)...")
    print("📱 Access at: http://localhost:8080 (mapped to 9082)")
    app.run(host='0.0.0.0', port=8080, debug=False)
