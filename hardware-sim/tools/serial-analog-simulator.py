#!/usr/bin/env python3
"""
SPI/UART/ADC Simulator - Serial protocols and analog testing
"""

import time
import json
import random
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# SPI Devices
spi_devices = {
    0: {'name': 'Flash Memory', 'size': '16MB', 'speed': '50MHz'},
    1: {'name': 'ADC', 'channels': 8, 'resolution': 12},
    2: {'name': 'DAC', 'channels': 2, 'resolution': 16},
    3: {'name': 'Display Controller', 'type': 'OLED'},
}

# UART Ports
uart_ports = {
    'UART0': {'baudrate': 115200, 'tx_buffer': [], 'rx_buffer': []},
    'UART1': {'baudrate': 9600, 'tx_buffer': [], 'rx_buffer': []},
    'UART2': {'baudrate': 921600, 'tx_buffer': [], 'rx_buffer': []},
}

# ADC Channels
adc_channels = {
    0: {'name': 'Battery Voltage', 'value': 3.7, 'min': 3.0, 'max': 4.2},
    1: {'name': 'Current Sense', 'value': 0.5, 'min': 0, 'max': 5.0},
    2: {'name': 'Temperature', 'value': 25.0, 'min': -40, 'max': 125},
    3: {'name': 'Light Sensor', 'value': 500, 'min': 0, 'max': 1023},
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Serial & Analog Simulator</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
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
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
        }
        .card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .terminal {
            background: #000;
            color: #0f0;
            padding: 10px;
            font-family: monospace;
            border-radius: 5px;
            height: 150px;
            overflow-y: auto;
            margin: 10px 0;
        }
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
        input, select {
            padding: 8px;
            margin: 5px;
            border-radius: 5px;
            border: 1px solid #ccc;
        }
        .gauge {
            width: 100%;
            height: 30px;
            background: #333;
            border-radius: 15px;
            margin: 10px 0;
            position: relative;
            overflow: hidden;
        }
        .gauge-fill {
            height: 100%;
            background: linear-gradient(90deg, #4CAF50, #8BC34A);
            border-radius: 15px;
            transition: width 0.3s;
        }
        .value-display {
            font-size: 1.5em;
            text-align: center;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⚡ Serial & Analog Simulator</h1>
            <p>SPI, UART, ADC/DAC testing for PCB validation</p>
        </div>
        
        <div class="grid">
            <!-- SPI Section -->
            <div class="card">
                <h2>📟 SPI Bus</h2>
                <select id="spi-device">
                    <option value="0">Flash Memory (CS0)</option>
                    <option value="1">ADC (CS1)</option>
                    <option value="2">DAC (CS2)</option>
                    <option value="3">Display (CS3)</option>
                </select>
                <select id="spi-speed">
                    <option value="1000000">1 MHz</option>
                    <option value="10000000">10 MHz</option>
                    <option value="50000000">50 MHz</option>
                </select>
                <br>
                <button onclick="spiRead()">Read</button>
                <button onclick="spiWrite()">Write</button>
                <button onclick="spiErase()">Erase</button>
                <button onclick="spiBenchmark()">Benchmark</button>
                <div class="terminal" id="spi-output"></div>
            </div>
            
            <!-- UART Section -->
            <div class="card">
                <h2>🔌 UART Ports</h2>
                <select id="uart-port">
                    <option value="UART0">UART0 (115200)</option>
                    <option value="UART1">UART1 (9600)</option>
                    <option value="UART2">UART2 (921600)</option>
                </select>
                <input type="text" id="uart-data" placeholder="Enter data to send">
                <br>
                <button onclick="uartSend()">Send</button>
                <button onclick="uartLoopback()">Loopback Test</button>
                <button onclick="uartStress()">Stress Test</button>
                <div class="terminal" id="uart-output"></div>
            </div>
            
            <!-- ADC Section -->
            <div class="card">
                <h2>📊 ADC Channels</h2>
                <div id="adc-channels">
                    <div>
                        <label>CH0: Battery</label>
                        <div class="gauge">
                            <div class="gauge-fill" id="adc0" style="width: 75%;"></div>
                        </div>
                        <div class="value-display" id="adc0-val">3.7V</div>
                    </div>
                    <div>
                        <label>CH1: Current</label>
                        <div class="gauge">
                            <div class="gauge-fill" id="adc1" style="width: 10%;"></div>
                        </div>
                        <div class="value-display" id="adc1-val">0.5A</div>
                    </div>
                </div>
                <button onclick="adcSample()">Sample All</button>
                <button onclick="adcCalibrate()">Calibrate</button>
                <button onclick="adcNoise()">Add Noise</button>
            </div>
            
            <!-- DAC Section -->
            <div class="card">
                <h2>🎚️ DAC Output</h2>
                <label>Channel 1:</label>
                <input type="range" id="dac1" min="0" max="4095" value="2048" oninput="dacUpdate(1)">
                <span id="dac1-val">2.5V</span>
                <br>
                <label>Channel 2:</label>
                <input type="range" id="dac2" min="0" max="4095" value="2048" oninput="dacUpdate(2)">
                <span id="dac2-val">2.5V</span>
                <br>
                <button onclick="dacSine()">Generate Sine</button>
                <button onclick="dacSquare()">Generate Square</button>
                <button onclick="dacRamp()">Generate Ramp</button>
            </div>
            
            <!-- PWM Section -->
            <div class="card">
                <h2>〰️ PWM Generator</h2>
                <label>Frequency (Hz):</label>
                <input type="number" id="pwm-freq" value="1000">
                <br>
                <label>Duty Cycle (%):</label>
                <input type="range" id="pwm-duty" min="0" max="100" value="50">
                <span id="pwm-duty-val">50%</span>
                <br>
                <button onclick="pwmStart()">Start</button>
                <button onclick="pwmStop()">Stop</button>
                <button onclick="pwmSweep()">Sweep</button>
                <canvas id="pwm-wave" width="350" height="100" style="background: #000; border-radius: 5px; margin-top: 10px;"></canvas>
            </div>
            
            <!-- Timing Analysis -->
            <div class="card">
                <h2>⏱️ Timing Analysis</h2>
                <button onclick="timingAnalysis()">Analyze Timing</button>
                <button onclick="jitterTest()">Jitter Test</button>
                <button onclick="setupHoldTest()">Setup/Hold Test</button>
                <div class="terminal" id="timing-output"></div>
            </div>
        </div>
    </div>
    
    <script>
        function spiRead() {
            const device = document.getElementById('spi-device').value;
            document.getElementById('spi-output').innerHTML += 
                `SPI Read CS${device}: 0xFF 0xA5 0x3C 0x00...\\n`;
        }
        
        function spiWrite() {
            document.getElementById('spi-output').innerHTML += 
                `SPI Write: Command 0x02, Data written successfully\\n`;
        }
        
        function spiBenchmark() {
            const speed = document.getElementById('spi-speed').value;
            const mbps = (speed / 1000000).toFixed(1);
            document.getElementById('spi-output').innerHTML += 
                `Benchmark: ${mbps} Mbps, 95% efficiency\\n`;
        }
        
        function uartSend() {
            const data = document.getElementById('uart-data').value;
            const port = document.getElementById('uart-port').value;
            document.getElementById('uart-output').innerHTML += 
                `TX [${port}]: ${data}\\n`;
            setTimeout(() => {
                document.getElementById('uart-output').innerHTML += 
                    `RX [${port}]: ${data} (loopback)\\n`;
            }, 100);
        }
        
        function uartLoopback() {
            document.getElementById('uart-output').innerHTML += 
                `Loopback test: 1000 bytes sent, 1000 bytes received, 0 errors\\n`;
        }
        
        function adcSample() {
            // Simulate ADC readings with noise
            const battery = (3.5 + Math.random() * 0.4).toFixed(2);
            const current = (Math.random() * 2).toFixed(2);
            
            document.getElementById('adc0-val').textContent = battery + 'V';
            document.getElementById('adc0').style.width = ((battery - 3.0) / 1.2 * 100) + '%';
            
            document.getElementById('adc1-val').textContent = current + 'A';
            document.getElementById('adc1').style.width = (current / 5 * 100) + '%';
        }
        
        function dacUpdate(channel) {
            const value = document.getElementById('dac' + channel).value;
            const voltage = (value / 4095 * 5).toFixed(2);
            document.getElementById('dac' + channel + '-val').textContent = voltage + 'V';
        }
        
        function pwmStart() {
            const canvas = document.getElementById('pwm-wave');
            const ctx = canvas.getContext('2d');
            const duty = document.getElementById('pwm-duty').value;
            
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.strokeStyle = '#0f0';
            ctx.lineWidth = 2;
            
            ctx.beginPath();
            for (let x = 0; x < canvas.width; x += 40) {
                const highWidth = 40 * duty / 100;
                ctx.moveTo(x, 80);
                ctx.lineTo(x, 20);
                ctx.lineTo(x + highWidth, 20);
                ctx.lineTo(x + highWidth, 80);
                ctx.lineTo(x + 40, 80);
            }
            ctx.stroke();
        }
        
        function timingAnalysis() {
            document.getElementById('timing-output').innerHTML = 
                `Setup time: 2.3ns (PASS)\\nHold time: 1.8ns (PASS)\\nPropagation delay: 5.6ns\\n`;
        }
        
        document.getElementById('pwm-duty').oninput = function() {
            document.getElementById('pwm-duty-val').textContent = this.value + '%';
            pwmStart();
        };
        
        // Missing function implementations
        function spiErase() {
            document.getElementById('spi-output').innerHTML += 
                `SPI Erase: Sector 0x1000 erased successfully\n`;
        }
        
        function uartStress() {
            document.getElementById('uart-output').innerHTML += 
                `Stress test: 1MB transferred at 921600 baud, 0 errors\n`;
        }
        
        function adcCalibrate() {
            document.getElementById('adc0-val').textContent = '3.70V';
            document.getElementById('adc1-val').textContent = '0.00A';
            document.getElementById('adc0').style.width = '75%';
            document.getElementById('adc1').style.width = '0%';
        }
        
        function adcNoise() {
            setInterval(() => {
                const battery = (3.5 + Math.random() * 0.4).toFixed(2);
                const current = (Math.random() * 2).toFixed(2);
                document.getElementById('adc0-val').textContent = battery + 'V';
                document.getElementById('adc1-val').textContent = current + 'A';
                document.getElementById('adc0').style.width = ((battery - 3.0) / 1.2 * 100) + '%';
                document.getElementById('adc1').style.width = (current / 5 * 100) + '%';
            }, 100);
        }
        
        function dacSine() {
            let angle = 0;
            setInterval(() => {
                const value = Math.floor(2048 + 2047 * Math.sin(angle));
                document.getElementById('dac1').value = value;
                dacUpdate(1);
                angle += 0.1;
            }, 50);
        }
        
        function dacSquare() {
            let high = true;
            setInterval(() => {
                const value = high ? 4095 : 0;
                document.getElementById('dac1').value = value;
                dacUpdate(1);
                high = !high;
            }, 500);
        }
        
        function dacRamp() {
            let value = 0;
            setInterval(() => {
                document.getElementById('dac1').value = value;
                dacUpdate(1);
                value = (value + 100) % 4096;
            }, 100);
        }
        
        function pwmStop() {
            const canvas = document.getElementById('pwm-wave');
            const ctx = canvas.getContext('2d');
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
        
        function pwmSweep() {
            let duty = 0;
            setInterval(() => {
                document.getElementById('pwm-duty').value = duty;
                document.getElementById('pwm-duty-val').textContent = duty + '%';
                pwmStart();
                duty = (duty + 5) % 101;
            }, 200);
        }
        
        function jitterTest() {
            document.getElementById('timing-output').innerHTML += 
                `Jitter: 125ps RMS, 850ps peak-to-peak\n`;
        }
        
        function setupHoldTest() {
            document.getElementById('timing-output').innerHTML += 
                `Setup/Hold violations: 0 detected across 1000 samples\n`;
        }
        
        // Initialize
        adcSample();
        pwmStart();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/spi/<device>/read', methods=['POST'])
def spi_read(device):
    data = [random.randint(0, 255) for _ in range(16)]
    return jsonify({'device': device, 'data': data})

@app.route('/uart/<port>/send', methods=['POST'])
def uart_send(port):
    data = request.json.get('data')
    uart_ports[port]['tx_buffer'].append(data)
    # Simulate loopback
    uart_ports[port]['rx_buffer'].append(data)
    return jsonify({'success': True})

@app.route('/adc/<int:channel>')
def adc_read(channel):
    if channel in adc_channels:
        value = adc_channels[channel]['value']
        # Add some noise
        value += random.uniform(-0.1, 0.1)
        return jsonify({'channel': channel, 'value': value})
    return jsonify({'error': 'Invalid channel'}), 404

if __name__ == '__main__':
    print("⚡ Serial & Analog Simulator started on port 8085")
    app.run(host='0.0.0.0', port=8085, debug=False)
