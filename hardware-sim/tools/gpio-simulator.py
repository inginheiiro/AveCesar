#!/usr/bin/env python3
"""
GPIO Simulator - Virtual GPIO pins with interrupts and PWM
"""

import time
import json
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Virtual GPIO state
gpio_pins = {}
pwm_pins = {}
interrupts = {}

# Initialize 40 GPIO pins (Raspberry Pi compatible)
for pin in range(1, 41):
    gpio_pins[pin] = {
        'mode': 'input',  # input/output
        'value': 0,        # 0/1
        'pull': 'none',    # none/up/down
        'interrupt': None, # none/rising/falling/both
        'pwm': False,
        'events': []
    }

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>GPIO Simulator</title>
    <style>
        body { font-family: Arial; margin: 20px; background: #f0f0f0; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .gpio-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }
        .gpio-pin { 
            background: white; 
            padding: 15px; 
            border-radius: 8px; 
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            text-align: center;
        }
        .gpio-pin.output { background: #e3f2fd; }
        .gpio-pin.input { background: #f3e5f5; }
        .gpio-pin.high { border: 3px solid #4caf50; }
        .gpio-pin.low { border: 3px solid #f44336; }
        .pin-number { font-size: 1.2em; font-weight: bold; color: #333; }
        .pin-mode { font-size: 0.9em; color: #666; margin: 5px 0; }
        .pin-value { font-size: 1.5em; margin: 10px 0; }
        .pin-controls { margin-top: 10px; }
        button { 
            padding: 5px 10px; 
            margin: 2px; 
            border: none; 
            border-radius: 4px; 
            cursor: pointer;
            background: #2196f3;
            color: white;
        }
        button:hover { background: #1976d2; }
        .pwm-control { margin-top: 10px; }
        .pwm-slider { width: 100%; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔌 GPIO Simulator</h1>
            <p>Virtual GPIO pins with interrupt and PWM support</p>
        </div>
        
        <div class="gpio-grid" id="gpio-grid">
            <!-- GPIO pins will be populated here -->
        </div>
    </div>
    
    <script>
        function updateGPIO() {
            fetch('/gpio/status')
                .then(response => response.json())
                .then(data => {
                    const grid = document.getElementById('gpio-grid');
                    grid.innerHTML = '';
                    
                    Object.keys(data).forEach(pin => {
                        const pinData = data[pin];
                        const pinDiv = document.createElement('div');
                        pinDiv.className = `gpio-pin ${pinData.mode} ${pinData.value ? 'high' : 'low'}`;
                        
                        pinDiv.innerHTML = `
                            <div class="pin-number">GPIO ${pin}</div>
                            <div class="pin-mode">${pinData.mode.toUpperCase()}</div>
                            <div class="pin-value">${pinData.value ? 'HIGH' : 'LOW'}</div>
                            <div class="pin-controls">
                                <button onclick="setMode(${pin}, '${pinData.mode === 'input' ? 'output' : 'input'}')">
                                    ${pinData.mode === 'input' ? 'Set Output' : 'Set Input'}
                                </button>
                                ${pinData.mode === 'output' ? `
                                    <button onclick="setValue(${pin}, ${pinData.value ? 0 : 1})">
                                        Toggle
                                    </button>
                                ` : ''}
                            </div>
                            ${pinData.pwm ? `
                                <div class="pwm-control">
                                    PWM: <input type="range" class="pwm-slider" 
                                           min="0" max="100" value="50"
                                           onchange="setPWM(${pin}, this.value)">
                                </div>
                            ` : ''}
                        `;
                        
                        grid.appendChild(pinDiv);
                    });
                });
        }
        
        function setMode(pin, mode) {
            fetch(`/gpio/${pin}/mode`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({mode: mode})
            }).then(() => updateGPIO());
        }
        
        function setValue(pin, value) {
            fetch(`/gpio/${pin}/value`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({value: value})
            }).then(() => updateGPIO());
        }
        
        function setPWM(pin, dutyCycle) {
            fetch(`/gpio/${pin}/pwm`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({duty_cycle: dutyCycle})
            });
        }
        
        // Update every second
        updateGPIO();
        setInterval(updateGPIO, 1000);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/gpio/status')
def gpio_status():
    return jsonify(gpio_pins)

@app.route('/gpio/<int:pin>/mode', methods=['POST'])
def set_gpio_mode(pin):
    if pin not in gpio_pins:
        return jsonify({'error': 'Invalid pin'}), 400
    
    data = request.json
    mode = data.get('mode', 'input')
    
    if mode in ['input', 'output']:
        gpio_pins[pin]['mode'] = mode
        print(f"GPIO {pin}: Mode set to {mode}")
        return jsonify({'success': True})
    
    return jsonify({'error': 'Invalid mode'}), 400

@app.route('/gpio/<int:pin>/value', methods=['GET', 'POST'])
def gpio_value(pin):
    if pin not in gpio_pins:
        return jsonify({'error': 'Invalid pin'}), 400
    
    if request.method == 'POST':
        data = request.json
        value = data.get('value', 0)
        
        if gpio_pins[pin]['mode'] == 'output':
            gpio_pins[pin]['value'] = int(value)
            print(f"GPIO {pin}: Value set to {value}")
            
            # Trigger interrupt if configured
            check_interrupt(pin, value)
            
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Pin is not in output mode'}), 400
    
    return jsonify({'value': gpio_pins[pin]['value']})

@app.route('/gpio/<int:pin>/interrupt', methods=['POST'])
def set_interrupt(pin):
    if pin not in gpio_pins:
        return jsonify({'error': 'Invalid pin'}), 400
    
    data = request.json
    trigger = data.get('trigger', None)  # rising/falling/both/none
    
    if trigger in ['rising', 'falling', 'both', None]:
        gpio_pins[pin]['interrupt'] = trigger
        print(f"GPIO {pin}: Interrupt set to {trigger}")
        return jsonify({'success': True})
    
    return jsonify({'error': 'Invalid trigger'}), 400

@app.route('/gpio/<int:pin>/pwm', methods=['POST'])
def set_pwm(pin):
    if pin not in gpio_pins:
        return jsonify({'error': 'Invalid pin'}), 400
    
    data = request.json
    frequency = data.get('frequency', 1000)  # Hz
    duty_cycle = data.get('duty_cycle', 50)  # Percentage
    
    if gpio_pins[pin]['mode'] == 'output':
        gpio_pins[pin]['pwm'] = True
        pwm_pins[pin] = {
            'frequency': frequency,
            'duty_cycle': duty_cycle
        }
        print(f"GPIO {pin}: PWM set to {frequency}Hz, {duty_cycle}% duty cycle")
        return jsonify({'success': True})
    
    return jsonify({'error': 'Pin must be in output mode'}), 400

def check_interrupt(pin, new_value):
    """Check and trigger interrupts"""
    if gpio_pins[pin]['interrupt']:
        old_value = gpio_pins[pin].get('old_value', 0)
        trigger = gpio_pins[pin]['interrupt']
        
        if trigger == 'rising' and old_value == 0 and new_value == 1:
            print(f"GPIO {pin}: INTERRUPT - Rising edge detected")
            gpio_pins[pin]['events'].append({
                'type': 'interrupt',
                'trigger': 'rising',
                'timestamp': time.time()
            })
        elif trigger == 'falling' and old_value == 1 and new_value == 0:
            print(f"GPIO {pin}: INTERRUPT - Falling edge detected")
            gpio_pins[pin]['events'].append({
                'type': 'interrupt',
                'trigger': 'falling',
                'timestamp': time.time()
            })
        elif trigger == 'both' and old_value != new_value:
            print(f"GPIO {pin}: INTERRUPT - Edge detected")
            gpio_pins[pin]['events'].append({
                'type': 'interrupt',
                'trigger': 'both',
                'timestamp': time.time()
            })
        
        gpio_pins[pin]['old_value'] = new_value

if __name__ == '__main__':
    print("🔌 GPIO Simulator started on port 8081")
    app.run(host='0.0.0.0', port=8081, debug=False)
