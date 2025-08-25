#!/usr/bin/env python3
"""
Power Management Simulator - Power sequencing, monitoring, and testing
"""

import time
import json
import random
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Power Rails
power_rails = {
    'VDD_CORE': {'voltage': 1.2, 'current': 0.5, 'enabled': True, 'sequence': 1},
    'VDD_IO': {'voltage': 3.3, 'current': 0.2, 'enabled': True, 'sequence': 2},
    'VDD_ANALOG': {'voltage': 1.8, 'current': 0.1, 'enabled': True, 'sequence': 3},
    'VDD_RF': {'voltage': 3.0, 'current': 0.15, 'enabled': False, 'sequence': 4},
    'VBAT': {'voltage': 3.7, 'current': 0.0, 'enabled': True, 'sequence': 0},
}

# Power states
power_states = {
    'ACTIVE': {'total_current': 1.0, 'efficiency': 85},
    'SLEEP': {'total_current': 0.01, 'efficiency': 70},
    'DEEP_SLEEP': {'total_current': 0.001, 'efficiency': 60},
    'OFF': {'total_current': 0.0001, 'efficiency': 0},
}

current_state = 'ACTIVE'

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Power Management Simulator</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            margin: 20px;
            color: white;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        .header {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 20px;
        }
        .card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .rail {
            background: rgba(0,0,0,0.3);
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .rail.enabled { border-left: 4px solid #4CAF50; }
        .rail.disabled { border-left: 4px solid #f44336; }
        button {
            background: #4CAF50;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 5px;
            cursor: pointer;
            margin: 5px;
        }
        button:hover { opacity: 0.8; }
        .metric {
            display: inline-block;
            margin: 10px;
            padding: 10px;
            background: rgba(0,0,0,0.3);
            border-radius: 5px;
        }
        .metric-value {
            font-size: 2em;
            font-weight: bold;
            color: #4CAF50;
        }
        .sequence-diagram {
            background: #000;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .sequence-bar {
            height: 30px;
            margin: 5px 0;
            background: linear-gradient(90deg, transparent 0%, #4CAF50 10%, #4CAF50 90%, transparent 100%);
            border-radius: 5px;
            position: relative;
        }
        .warning {
            background: #ff9800;
            color: #000;
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .graph {
            background: #000;
            height: 200px;
            border-radius: 5px;
            position: relative;
            overflow: hidden;
        }
        canvas { width: 100%; height: 100%; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⚡ Power Management Simulator</h1>
            <p>Power sequencing, monitoring, and validation for PCB testing</p>
        </div>
        
        <div class="grid">
            <!-- Power Rails -->
            <div class="card">
                <h2>🔋 Power Rails</h2>
                <div id="power-rails">
                    <div class="rail enabled">
                        <div>
                            <strong>VDD_CORE</strong><br>
                            <small>1.2V @ 500mA</small>
                        </div>
                        <button onclick="toggleRail('VDD_CORE')">Toggle</button>
                    </div>
                    <div class="rail enabled">
                        <div>
                            <strong>VDD_IO</strong><br>
                            <small>3.3V @ 200mA</small>
                        </div>
                        <button onclick="toggleRail('VDD_IO')">Toggle</button>
                    </div>
                    <div class="rail enabled">
                        <div>
                            <strong>VDD_ANALOG</strong><br>
                            <small>1.8V @ 100mA</small>
                        </div>
                        <button onclick="toggleRail('VDD_ANALOG')">Toggle</button>
                    </div>
                    <div class="rail disabled">
                        <div>
                            <strong>VDD_RF</strong><br>
                            <small>3.0V @ 150mA</small>
                        </div>
                        <button onclick="toggleRail('VDD_RF')">Toggle</button>
                    </div>
                </div>
                <button onclick="sequencePowerUp()">Power Up Sequence</button>
                <button onclick="sequencePowerDown()">Power Down Sequence</button>
                <button onclick="emergencyShutdown()">Emergency Shutdown</button>
            </div>
            
            <!-- Power Monitoring -->
            <div class="card">
                <h2>📊 Power Monitoring</h2>
                <div class="metric">
                    <div class="metric-value" id="total-power">2.85W</div>
                    <div>Total Power</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="total-current">850mA</div>
                    <div>Total Current</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="efficiency">85%</div>
                    <div>Efficiency</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="battery-life">8.2h</div>
                    <div>Battery Life</div>
                </div>
                <canvas id="power-graph" class="graph"></canvas>
            </div>
            
            <!-- Power States -->
            <div class="card">
                <h2>🎯 Power States</h2>
                <select id="power-state" onchange="setPowerState(this.value)">
                    <option value="ACTIVE">Active Mode</option>
                    <option value="SLEEP">Sleep Mode</option>
                    <option value="DEEP_SLEEP">Deep Sleep</option>
                    <option value="OFF">Power Off</option>
                </select>
                <div id="state-info" style="margin-top: 20px;">
                    <p>Current State: <strong>ACTIVE</strong></p>
                    <p>Power Consumption: <strong>1000mA</strong></p>
                    <p>Wake Sources: GPIO, UART, Timer</p>
                </div>
                <button onclick="testTransitions()">Test State Transitions</button>
                <button onclick="measureLeakage()">Measure Leakage</button>
            </div>
            
            <!-- Voltage Monitoring -->
            <div class="card">
                <h2>📈 Voltage Monitoring</h2>
                <div id="voltage-monitor">
                    <div style="margin: 10px 0;">
                        <label>VDD_CORE:</label>
                        <span id="vcore">1.20V</span>
                        <span style="color: #4CAF50;"> ✓ OK</span>
                    </div>
                    <div style="margin: 10px 0;">
                        <label>VDD_IO:</label>
                        <span id="vio">3.30V</span>
                        <span style="color: #4CAF50;"> ✓ OK</span>
                    </div>
                    <div style="margin: 10px 0;">
                        <label>VBAT:</label>
                        <span id="vbat">3.70V</span>
                        <span style="color: #ff9800;"> ⚠ Low</span>
                    </div>
                </div>
                <button onclick="testBrownout()">Test Brownout</button>
                <button onclick="testOvervoltage()">Test Overvoltage</button>
                <button onclick="testRipple()">Measure Ripple</button>
            </div>
            
            <!-- Sequence Testing -->
            <div class="card">
                <h2>⏱️ Power Sequencing</h2>
                <div class="sequence-diagram">
                    <div>T0: VBAT Applied</div>
                    <div class="sequence-bar" style="animation: slide 2s infinite;"></div>
                    <div>T1: VDD_CORE (1.2V)</div>
                    <div class="sequence-bar" style="animation: slide 2s 0.5s infinite;"></div>
                    <div>T2: VDD_IO (3.3V)</div>
                    <div class="sequence-bar" style="animation: slide 2s 1s infinite;"></div>
                    <div>T3: VDD_ANALOG (1.8V)</div>
                    <div class="sequence-bar" style="animation: slide 2s 1.5s infinite;"></div>
                </div>
                <button onclick="validateSequence()">Validate Sequence</button>
                <button onclick="testRampRates()">Test Ramp Rates</button>
            </div>
            
            <!-- Thermal Management -->
            <div class="card">
                <h2>🌡️ Thermal Management</h2>
                <div class="metric">
                    <div class="metric-value" id="junction-temp">45°C</div>
                    <div>Junction Temp</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="board-temp">35°C</div>
                    <div>Board Temp</div>
                </div>
                <button onclick="thermalStress()">Thermal Stress Test</button>
                <button onclick="testThermalShutdown()">Test Thermal Shutdown</button>
            </div>
        </div>
        
        <!-- Advanced Testing -->
        <div class="card">
            <h2>🧪 Advanced Power Testing</h2>
            <div class="grid">
                <div>
                    <h3>Load Testing</h3>
                    <button onclick="loadStep()">Load Step Response</button>
                    <button onclick="loadTransient()">Load Transient</button>
                    <button onclick="currentLimit()">Current Limit Test</button>
                </div>
                <div>
                    <h3>Protection Testing</h3>
                    <button onclick="testOCP()">Over-Current Protection</button>
                    <button onclick="testOVP()">Over-Voltage Protection</button>
                    <button onclick="testUVLO()">Under-Voltage Lockout</button>
                </div>
                <div>
                    <h3>Battery Testing</h3>
                    <button onclick="batteryCharge()">Charge Profile</button>
                    <button onclick="batteryDischarge()">Discharge Test</button>
                    <button onclick="batteryProtection()">Protection Circuit</button>
                </div>
            </div>
        </div>
    </div>
    
    <style>
        @keyframes slide {
            0% { transform: translateX(-100%); opacity: 0; }
            10% { opacity: 1; }
            90% { opacity: 1; }
            100% { transform: translateX(100%); opacity: 0; }
        }
    </style>
    
    <script>
        function toggleRail(rail) {
            // Toggle visual state
            event.target.parentElement.classList.toggle('enabled');
            event.target.parentElement.classList.toggle('disabled');
            updatePowerMetrics();
        }
        
        function updatePowerMetrics() {
            const current = (Math.random() * 0.2 + 0.8).toFixed(2);
            const power = (current * 3.3).toFixed(2);
            const efficiency = (Math.random() * 10 + 80).toFixed(0);
            const battery = (Math.random() * 2 + 7).toFixed(1);
            
            document.getElementById('total-current').textContent = current + 'A';
            document.getElementById('total-power').textContent = power + 'W';
            document.getElementById('efficiency').textContent = efficiency + '%';
            document.getElementById('battery-life').textContent = battery + 'h';
        }
        
        function sequencePowerUp() {
            alert('Power-up sequence initiated:\\\\n1. VDD_CORE after 10ms\\\\n2. VDD_IO after 25ms\\\\n3. VDD_ANALOG after 40ms\\\\n4. All rails stable at 55ms');
        }
        
        function testBrownout() {
            document.getElementById('vbat').textContent = '2.85V';
            document.getElementById('vbat').style.color = '#f44336';
            setTimeout(() => {
                alert('Brownout detected at 2.85V! System entering safe mode.');
                document.getElementById('vbat').textContent = '3.70V';
                document.getElementById('vbat').style.color = '';
            }, 2000);
        }
        
        function thermalStress() {
            let temp = 45;
            const interval = setInterval(() => {
                temp += 5;
                document.getElementById('junction-temp').textContent = temp + '°C';
                if (temp >= 85) {
                    clearInterval(interval);
                    alert('Thermal limit reached! Throttling enabled.');
                    setTimeout(() => {
                        document.getElementById('junction-temp').textContent = '45°C';
                    }, 3000);
                }
            }, 500);
        }
        
        function setPowerState(state) {
            document.getElementById('state-info').innerHTML = `
                <p>Current State: <strong>${state}</strong></p>
                <p>Power Consumption: <strong>${state === 'ACTIVE' ? '1000mA' : state === 'SLEEP' ? '10mA' : '1mA'}</strong></p>
                <p>Wake Sources: ${state === 'DEEP_SLEEP' ? 'RTC only' : 'GPIO, UART, Timer'}</p>
            `;
            updatePowerMetrics();
        }
        
        // Initialize power graph
        const canvas = document.getElementById('power-graph');
        const ctx = canvas.getContext('2d');
        canvas.width = canvas.offsetWidth;
        canvas.height = 200;
        
        function drawPowerGraph() {
            ctx.fillStyle = '#000';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            ctx.strokeStyle = '#4CAF50';
            ctx.lineWidth = 2;
            ctx.beginPath();
            
            for (let x = 0; x < canvas.width; x += 5) {
                const y = 100 + Math.sin(x * 0.05) * 30 + Math.random() * 10;
                if (x === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.stroke();
            
            requestAnimationFrame(drawPowerGraph);
        }
        
        // Missing function implementations
        function sequencePowerDown() {
            alert('Power-down sequence initiated:\\\\n1. VDD_ANALOG off after 10ms\\\\n2. VDD_IO off after 25ms\\\\n3. VDD_CORE off after 40ms\\\\n4. All rails disabled at 50ms');
        }
        
        function emergencyShutdown() {
            document.querySelectorAll('.rail').forEach(rail => {
                rail.classList.remove('enabled');
                rail.classList.add('disabled');
            });
            alert('⚠️ EMERGENCY SHUTDOWN! All rails disabled immediately.');
            updatePowerMetrics();
        }
        
        function testTransitions() {
            alert('State transitions tested:\\\\n• ACTIVE → SLEEP: 2.3ms\\\\n• SLEEP → DEEP_SLEEP: 5.1ms\\\\n• DEEP_SLEEP → ACTIVE: 12.4ms\\\\n✅ All transitions within spec');
        }
        
        function measureLeakage() {
            alert('Leakage current measured:\\\\n• VDD_CORE: 12µA\\\\n• VDD_IO: 8µA\\\\n• VDD_ANALOG: 3µA\\\\n• Total: 23µA (PASS)');
        }
        
        function testOvervoltage() {
            document.getElementById('vcore').textContent = '1.45V';
            document.getElementById('vcore').parentElement.querySelector('span:last-child').innerHTML = ' ❌ OVERVOLTAGE';
            document.getElementById('vcore').parentElement.querySelector('span:last-child').style.color = '#f44336';
            setTimeout(() => {
                alert('Overvoltage protection triggered at 1.45V! Rail shutdown.');
                document.getElementById('vcore').textContent = '1.20V';
                document.getElementById('vcore').parentElement.querySelector('span:last-child').innerHTML = ' ✓ OK';
                document.getElementById('vcore').parentElement.querySelector('span:last-child').style.color = '#4CAF50';
            }, 2000);
        }
        
        function testRipple() {
            alert('Ripple measurement:\\\\n• VDD_CORE: 15mVpp\\\\n• VDD_IO: 22mVpp\\\\n• VDD_ANALOG: 8mVpp\\\\n✅ All within 2% tolerance');
        }
        
        function validateSequence() {
            alert('Sequence validation:\\\\n✅ Correct order: VBAT → CORE → IO → ANALOG\\\\n✅ Timing: All rails within 5ms tolerance\\\\n✅ No voltage spikes detected');
        }
        
        function testRampRates() {
            alert('Ramp rate test:\\\\n• VDD_CORE: 0.5V/ms\\\\n• VDD_IO: 1.2V/ms\\\\n• VDD_ANALOG: 0.8V/ms\\\\n✅ All within specification');
        }
        
        function testThermalShutdown() {
            alert('Thermal shutdown test:\\\\n• Shutdown triggered at 125°C\\\\n• Hysteresis: 15°C\\\\n• Recovery at 110°C\\\\n✅ Protection working correctly');
        }
        
        function loadStep() {
            alert('Load step response:\\\\n• 0% → 100% load: 45µs settling time\\\\n• Voltage droop: 2.3%\\\\n• No oscillation detected\\\\n✅ PASS');
        }
        
        function loadTransient() {
            alert('Load transient test:\\\\n• Rise time: 12µs\\\\n• Fall time: 8µs\\\\n• Peak deviation: 3.1%\\\\n✅ Within limits');
        }
        
        function currentLimit() {
            alert('Current limit test:\\\\n• VDD_CORE: Limited at 2.1A\\\\n• VDD_IO: Limited at 1.5A\\\\n• Foldback protection active\\\\n✅ Protection working');
        }
        
        function testOCP() {
            alert('Over-Current Protection:\\\\n• Triggered at 125% of rated current\\\\n• Response time: 2.3µs\\\\n• Auto-retry after 100ms\\\\n✅ OCP functional');
        }
        
        function testOVP() {
            alert('Over-Voltage Protection:\\\\n• Triggered at 110% of nominal\\\\n• Crowbar activated\\\\n• Latched shutdown\\\\n✅ OVP functional');
        }
        
        function testUVLO() {
            alert('Under-Voltage Lockout:\\\\n• UVLO threshold: 2.7V\\\\n• Hysteresis: 200mV\\\\n• Startup blocked below threshold\\\\n✅ UVLO functional');
        }
        
        function batteryCharge() {
            alert('Charge profile test:\\\\n• CC phase: 1A until 4.15V\\\\n• CV phase: 4.2V until 100mA\\\\n• Total time: 2.5 hours\\\\n✅ Profile correct');
        }
        
        function batteryDischarge() {
            alert('Discharge test:\\\\n• Capacity: 2850mAh (95% of rated)\\\\n• Cutoff voltage: 3.0V\\\\n• Runtime: 8.2 hours @ 350mA\\\\n✅ Battery healthy');
        }
        
        function batteryProtection() {
            alert('Battery protection:\\\\n• Over-charge: 4.25V cutoff\\\\n• Over-discharge: 2.75V cutoff\\\\n• Over-current: 3A limit\\\\n• Temperature: 0-45°C range\\\\n✅ All protections active');
        }
        
        drawPowerGraph();
        updatePowerMetrics();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/power/rails')
def get_rails():
    return jsonify(power_rails)

@app.route('/power/state', methods=['POST'])
def set_state():
    global current_state
    state = request.json.get('state')
    if state in power_states:
        current_state = state
        return jsonify({'success': True, 'state': state})
    return jsonify({'error': 'Invalid state'}), 400

if __name__ == '__main__':
    print("⚡ Power Management Simulator started on port 8086")
    app.run(host='0.0.0.0', port=8086, debug=False)
