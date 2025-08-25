#!/usr/bin/env python3
"""
AUTOSAR Configuration Helper
Simplified configuration management for AUTOSAR development
"""

import json
import os

def create_default_config():
    """Create default AUTOSAR configuration"""
    config = {
        "system": {
            "name": "SimpleECU",
            "version": "1.0.0",
            "cpu": "ARM_CORTEX_M4",
            "memory": {
                "flash": "512KB",
                "ram": "64KB"
            }
        },
        "communication": {
            "can": {
                "interfaces": ["vcan0", "vcan1"],
                "baudrate": 500000,
                "messages": [
                    {"id": "0x123", "name": "EngineData", "dlc": 8},
                    {"id": "0x124", "name": "VehicleSpeed", "dlc": 8},
                    {"id": "0x7DF", "name": "DiagnosticRequest", "dlc": 8}
                ]
            }
        },
        "runnables": [
            {
                "name": "MainTask",
                "period_ms": 100,
                "priority": 10
            },
            {
                "name": "FastTask", 
                "period_ms": 10,
                "priority": 20
            }
        ]
    }
    
    with open('/config/autosar_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Default AUTOSAR configuration created")
    return config

if __name__ == "__main__":
    create_default_config()
