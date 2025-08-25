/*
 * I2C Test Example
 * Test I2C communication with virtual devices
 */

#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <unistd.h>
#include <string.h>

// I2C addresses for virtual devices
#define I2C_TEMP_SENSOR  0x48  // LM75 temperature sensor
#define I2C_EEPROM       0x50  // 24C256 EEPROM
#define I2C_RTC          0x68  // DS3231 RTC
#define I2C_PRESSURE     0x76  // BMP280 pressure sensor

// Virtual I2C bus
typedef struct {
    uint8_t address;
    uint8_t *data;
    size_t size;
} i2c_device_t;

// I2C write function
int i2c_write(uint8_t addr, uint8_t reg, uint8_t *data, size_t len) {
    printf("I2C Write: addr=0x%02X, reg=0x%02X, len=%zu\n", addr, reg, len);
    printf("  Data: ");
    for (size_t i = 0; i < len; i++) {
        printf("0x%02X ", data[i]);
    }
    printf("\n");
    return 0;
}

// I2C read function
int i2c_read(uint8_t addr, uint8_t reg, uint8_t *data, size_t len) {
    printf("I2C Read: addr=0x%02X, reg=0x%02X, len=%zu\n", addr, reg, len);
    
    // Simulate reading data based on device
    switch (addr) {
        case I2C_TEMP_SENSOR:
            // Temperature sensor - return 25.5°C
            data[0] = 0x19;  // MSB
            data[1] = 0x80;  // LSB (0.5°C)
            break;
            
        case I2C_PRESSURE:
            // Pressure sensor - return 1013.25 hPa
            data[0] = 0x80;  // MSB
            data[1] = 0x00;  // LSB
            break;
            
        case I2C_RTC:
            // RTC - return current time (mocked)
            data[0] = 0x30;  // Seconds (30)
            data[1] = 0x15;  // Minutes (15)
            data[2] = 0x14;  // Hours (14:00)
            break;
            
        default:
            // Default data
            for (size_t i = 0; i < len; i++) {
                data[i] = i;
            }
    }
    
    printf("  Data: ");
    for (size_t i = 0; i < len; i++) {
        printf("0x%02X ", data[i]);
    }
    printf("\n");
    
    return 0;
}

// Scan I2C bus for devices
void i2c_scan(void) {
    printf("Scanning I2C bus...\n");
    printf("Found devices at addresses:\n");
    
    // Simulate finding devices
    uint8_t devices[] = {I2C_TEMP_SENSOR, I2C_EEPROM, I2C_RTC, I2C_PRESSURE};
    const char *names[] = {"Temperature (LM75)", "EEPROM (24C256)", 
                           "RTC (DS3231)", "Pressure (BMP280)"};
    
    for (int i = 0; i < 4; i++) {
        printf("  0x%02X - %s\n", devices[i], names[i]);
    }
}

// Read temperature from sensor
float read_temperature(void) {
    uint8_t data[2];
    i2c_read(I2C_TEMP_SENSOR, 0x00, data, 2);
    
    // Convert to temperature (11-bit, 0.125°C resolution)
    int16_t raw = (data[0] << 8) | data[1];
    raw >>= 5;  // Shift out unused bits
    float temp = raw * 0.125;
    
    return temp;
}

// Read pressure from sensor
float read_pressure(void) {
    uint8_t data[3];
    i2c_read(I2C_PRESSURE, 0xF7, data, 3);
    
    // Convert to pressure (20-bit value)
    uint32_t raw = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4);
    float pressure = raw / 256.0;  // Simplified conversion
    
    return pressure;
}

// EEPROM operations
int eeprom_write(uint16_t addr, uint8_t *data, size_t len) {
    printf("EEPROM Write: addr=0x%04X, len=%zu\n", addr, len);
    
    // Send address and data
    uint8_t buffer[len + 2];
    buffer[0] = (addr >> 8) & 0xFF;  // Address MSB
    buffer[1] = addr & 0xFF;         // Address LSB
    memcpy(&buffer[2], data, len);
    
    i2c_write(I2C_EEPROM, 0, buffer, len + 2);
    
    // Wait for write to complete (typical 5ms)
    usleep(5000);
    
    return 0;
}

int eeprom_read(uint16_t addr, uint8_t *data, size_t len) {
    printf("EEPROM Read: addr=0x%04X, len=%zu\n", addr, len);
    
    // Set address pointer
    uint8_t addr_bytes[2];
    addr_bytes[0] = (addr >> 8) & 0xFF;
    addr_bytes[1] = addr & 0xFF;
    i2c_write(I2C_EEPROM, 0, addr_bytes, 2);
    
    // Read data
    i2c_read(I2C_EEPROM, 0, data, len);
    
    return 0;
}

// Main test function
int main(void) {
    printf("🔌 I2C Test Starting...\n");
    printf("======================\n\n");
    
    printf("📋 Test 1: I2C Bus Scan\n");
    printf("-----------------------\n");
    i2c_scan();
    
    printf("\n📋 Test 2: Temperature Sensor\n");
    printf("-----------------------------\n");
    for (int i = 0; i < 3; i++) {
        float temp = read_temperature();
        printf("Temperature: %.2f°C\n", temp);
        sleep(1);
    }
    
    printf("\n📋 Test 3: Pressure Sensor\n");
    printf("--------------------------\n");
    for (int i = 0; i < 3; i++) {
        float pressure = read_pressure();
        printf("Pressure: %.2f hPa\n", pressure);
        sleep(1);
    }
    
    printf("\n📋 Test 4: EEPROM Read/Write\n");
    printf("----------------------------\n");
    
    // Write data to EEPROM
    uint8_t write_data[] = "Hello I2C!";
    eeprom_write(0x0000, write_data, sizeof(write_data));
    printf("Written: %s\n", write_data);
    
    // Read data back
    uint8_t read_data[sizeof(write_data)];
    eeprom_read(0x0000, read_data, sizeof(read_data));
    printf("Read back: %s\n", read_data);
    
    printf("\n📋 Test 5: RTC Time Read\n");
    printf("------------------------\n");
    uint8_t time_data[3];
    i2c_read(I2C_RTC, 0x00, time_data, 3);
    
    // Convert BCD to decimal
    uint8_t seconds = ((time_data[0] >> 4) * 10) + (time_data[0] & 0x0F);
    uint8_t minutes = ((time_data[1] >> 4) * 10) + (time_data[1] & 0x0F);
    uint8_t hours = ((time_data[2] >> 4) * 10) + (time_data[2] & 0x0F);
    
    printf("Current time: %02d:%02d:%02d\n", hours, minutes, seconds);
    
    printf("\n✅ I2C Test Complete!\n");
    
    return 0;
}
