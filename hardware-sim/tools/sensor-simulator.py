#!/usr/bin/env python3
"""
Sensor Simulator - Virtual sensors with realistic data
"""

import time
import random
import json
import math
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Sensor data storage
sensors = {
    'temperature': {
        'value': 25.0,
        'unit': '°C',
        'min': -40,
        'max': 85,
        'noise': 0.1
    },
    'humidity': {
        'value': 65.0,
        'unit': '%',
        'min': 0,
        'max': 100,
        'noise': 0.5
    },
    'pressure': {
        'value': 1013.25,
        'unit': 'hPa',
        'min': 900,
        'max': 1100,
        'noise': 0.1
    },
    'light': {
        'value': 500,
        'unit': 'lux',
        'min': 0,
        'max': 10000,
        'noise': 10
    },
    'accelerometer_x': {
        'value': 0.0,
        'unit': 'm/s²',
        'min': -20,
        'max': 20,
        'noise': 0.01
    },
    'accelerometer_y': {
        'value': 0.0,
        'unit': 'm/s²',
        'min': -20,
        'max': 20,
        'noise': 0.01
    },
    'accelerometer_z': {
        'value': 9.81,
        'unit': 'm/s²',
        'min': -20,
        'max': 20,
        'noise': 0.01
    },
    'gyroscope_x': {
        'value': 0.0,
        'unit': '°/s',
        'min': -250,
        'max': 250,
        'noise': 0.1
    },
    'gyroscope_y': {
        'value': 0.0,
        'unit': '°/s',
        'min': -250,
        'max': 250,
        'noise': 0.1
    },
    'gyroscope_z': {
        'value': 0.0,
        'unit': '°/s',
        'min': -250,
        'max': 250,
        'noise': 0.1
    },
    'battery_voltage': {
        'value': 3.7,
        'unit': 'V',
        'min': 3.0,
        'max': 4.2,
        'noise': 0.01
    },
    'battery_current': {
        'value': 0.5,
        'unit': 'A',
        'min': 0,
        'max': 2,
        'noise': 0.01
    },
    'cpu_temperature': {
        'value': 45.0,
        'unit': '°C',
        'min': 20,
        'max': 100,
        'noise': 0.5
    }
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Sensor Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { 
            font-family: Arial; 
            margin: 0; 
            padding: 20px; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        .header { 
            background: white; 
            padding: 20px 30px; 
            border-radius: 15px; 
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        h1 { color: #2d3748; margin: 0; }
        .sensor-grid { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
            gap: 20px; 
        }
        .sensor-card { 
            background: white; 
            padding: 20px; 
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        .sensor-name { 
            font-weight: bold; 
            color: #4a5568;
            margin-bottom: 10px;
        }
        .sensor-value { 
            font-size: 2em; 
            color: #667eea;
            margin: 10px 0;
        }
        .sensor-unit { 
            color: #718096; 
        }
        .sensor-chart { 
            height: 100px; 
            margin-top: 15px;
        }
        .control-panel {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        button {
            padding: 10px 20px;
            margin: 5px;
            border: none;
            border-radius: 5px;
            background: #667eea;
            color: white;
            cursor: pointer;
        }
        button:hover { background: #5a67d8; }
        .scenario-btn {
            background: #48bb78;
        }
        .scenario-btn:hover { background: #38a169; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Sensor Dashboard</h1>
            <p>Real-time virtual sensor data simulation</p>
        </div>
        
        <div class="control-panel">
            <h3>Simulation Scenarios</h3>
            <button class="scenario-btn" onclick="setScenario('normal')">Normal</button>
            <button class="scenario-btn" onclick="setScenario('hot')">Hot Environment</button>
            <button class="scenario-btn" onclick="setScenario('cold')">Cold Environment</button>
            <button class="scenario-btn" onclick="setScenario('vibration')">Vibration</button>
            <button class="scenario-btn" onclick="setScenario('rotation')">Rotation</button>
            <button class="scenario-btn" onclick="setScenario('low_battery')">Low Battery</button>
        </div>
        
        <div class="sensor-grid" id="sensor-grid">
            <!-- Sensor cards will be populated here -->
        </div>
    </div>
    
    <script>
        const charts = {};
        const chartData = {};
        
        function createSensorCard(name, data) {
            const card = document.createElement('div');
            card.className = 'sensor-card';
            card.innerHTML = `
                <div class="sensor-name">${name.replace(/_/g, ' ').toUpperCase()}</div>
                <div class="sensor-value" id="value-${name}">
                    ${data.value.toFixed(2)}
                    <span class="sensor-unit">${data.unit}</span>
                </div>
                <canvas id="chart-${name}" class="sensor-chart"></canvas>
            `;
            return card;
        }
        
        function initCharts() {
            fetch('/sensors/data')
                .then(response => response.json())
                .then(data => {
                    const grid = document.getElementById('sensor-grid');
                    grid.innerHTML = '';
                    
                    Object.keys(data).forEach(name => {
                        const card = createSensorCard(name, data[name]);
                        grid.appendChild(card);
                        
                        // Initialize chart data
                        chartData[name] = {
                            labels: [],
                            data: []
                        };
                        
                        // Create chart
                        const ctx = document.getElementById(`chart-${name}`).getContext('2d');
                        charts[name] = new Chart(ctx, {
                            type: 'line',
                            data: {
                                labels: chartData[name].labels,
                                datasets: [{
                                    data: chartData[name].data,
                                    borderColor: '#667eea',
                                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                                    borderWidth: 2,
                                    pointRadius: 0,
                                    tension: 0.4
                                }]
                            },
                            options: {
                                responsive: true,
                                maintainAspectRatio: false,
                                plugins: {
                                    legend: { display: false }
                                },
                                scales: {
                                    x: { display: false },
                                    y: { 
                                        display: true,
                                        min: data[name].min,
                                        max: data[name].max
                                    }
                                }
                            }
                        });
                    });
                });
        }
        
        function updateSensors() {
            fetch('/sensors/data')
                .then(response => response.json())
                .then(data => {
                    Object.keys(data).forEach(name => {
                        // Update value
                        const valueEl = document.getElementById(`value-${name}`);
                        if (valueEl) {
                            valueEl.innerHTML = `
                                ${data[name].value.toFixed(2)}
                                <span class="sensor-unit">${data[name].unit}</span>
                            `;
                        }
                        
                        // Update chart
                        if (charts[name]) {
                            const now = new Date().toLocaleTimeString();
                            chartData[name].labels.push(now);
                            chartData[name].data.push(data[name].value);
                            
                            // Keep only last 20 points
                            if (chartData[name].labels.length > 20) {
                                chartData[name].labels.shift();
                                chartData[name].data.shift();
                            }
                            
                            charts[name].update('none');
                        }
                    });
                });
        }
        
        function setScenario(scenario) {
            fetch('/sensors/scenario', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({scenario: scenario})
            });
        }
        
        // Initialize and start updates
        initCharts();
        setInterval(updateSensors, 1000);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/sensors/data')
def get_sensor_data():
    return jsonify(sensors)

@app.route('/sensors/<sensor>/value', methods=['GET', 'POST'])
def sensor_value(sensor):
    if sensor not in sensors:
        return jsonify({'error': 'Unknown sensor'}), 404
    
    if request.method == 'POST':
        data = request.json
        value = float(data.get('value', 0))
        sensors[sensor]['value'] = max(min(value, sensors[sensor]['max']), sensors[sensor]['min'])
        return jsonify({'success': True})
    
    return jsonify({'value': sensors[sensor]['value'], 'unit': sensors[sensor]['unit']})

@app.route('/sensors/scenario', methods=['POST'])
def set_scenario():
    data = request.json
    scenario = data.get('scenario', 'normal')
    
    if scenario == 'hot':
        sensors['temperature']['value'] = 45.0
        sensors['cpu_temperature']['value'] = 75.0
        sensors['humidity']['value'] = 30.0
    elif scenario == 'cold':
        sensors['temperature']['value'] = -10.0
        sensors['cpu_temperature']['value'] = 25.0
        sensors['humidity']['value'] = 80.0
    elif scenario == 'vibration':
        sensors['accelerometer_x']['value'] = 5.0
        sensors['accelerometer_y']['value'] = 3.0
        sensors['accelerometer_z']['value'] = 12.0
    elif scenario == 'rotation':
        sensors['gyroscope_x']['value'] = 45.0
        sensors['gyroscope_y']['value'] = 30.0
        sensors['gyroscope_z']['value'] = 60.0
    elif scenario == 'low_battery':
        sensors['battery_voltage']['value'] = 3.2
        sensors['battery_current']['value'] = 1.5
    else:  # normal
        sensors['temperature']['value'] = 25.0
        sensors['cpu_temperature']['value'] = 45.0
        sensors['humidity']['value'] = 65.0
        sensors['accelerometer_x']['value'] = 0.0
        sensors['accelerometer_y']['value'] = 0.0
        sensors['accelerometer_z']['value'] = 9.81
        sensors['gyroscope_x']['value'] = 0.0
        sensors['gyroscope_y']['value'] = 0.0
        sensors['gyroscope_z']['value'] = 0.0
        sensors['battery_voltage']['value'] = 3.7
        sensors['battery_current']['value'] = 0.5
    
    print(f"Scenario set to: {scenario}")
    return jsonify({'success': True})

if __name__ == '__main__':
    print("📊 Sensor Simulator started on port 8083")
    app.run(host='0.0.0.0', port=8083, debug=False)
