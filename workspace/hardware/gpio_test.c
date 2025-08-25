/*
 * GPIO Test Example
 * Test GPIO functionality with virtual pins
 */

#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <unistd.h>
#include <string.h>
#include <stdlib.h>

// GPIO modes
#define GPIO_INPUT  0
#define GPIO_OUTPUT 1

// GPIO states
#define GPIO_LOW  0
#define GPIO_HIGH 1

// Virtual GPIO structure
typedef struct {
    uint8_t pin;
    uint8_t mode;
    uint8_t value;
} gpio_t;

// Initialize GPIO pin
int gpio_init(gpio_t *gpio, uint8_t pin, uint8_t mode) {
    gpio->pin = pin;
    gpio->mode = mode;
    gpio->value = GPIO_LOW;
    
    printf("GPIO %d initialized as %s\n", pin, 
           mode == GPIO_OUTPUT ? "OUTPUT" : "INPUT");
    return 0;
}

// Write to GPIO pin
int gpio_write(gpio_t *gpio, uint8_t value) {
    if (gpio->mode != GPIO_OUTPUT) {
        printf("Error: GPIO %d is not in output mode\n", gpio->pin);
        return -1;
    }
    
    gpio->value = value;
    printf("GPIO %d set to %s\n", gpio->pin, value ? "HIGH" : "LOW");
    return 0;
}

// Read from GPIO pin
uint8_t gpio_read(gpio_t *gpio) {
    printf("GPIO %d read: %s\n", gpio->pin, gpio->value ? "HIGH" : "LOW");
    return gpio->value;
}

// PWM control
int gpio_pwm(gpio_t *gpio, uint32_t frequency, uint8_t duty_cycle) {
    if (gpio->mode != GPIO_OUTPUT) {
        printf("Error: GPIO %d is not in output mode\n", gpio->pin);
        return -1;
    }
    
    printf("GPIO %d: PWM set to %u Hz, %u%% duty cycle\n", 
           gpio->pin, frequency, duty_cycle);
    
    // Simulate PWM
    uint32_t period_us = 1000000 / frequency;
    uint32_t on_time_us = (period_us * duty_cycle) / 100;
    uint32_t off_time_us = period_us - on_time_us;
    
    for (int i = 0; i < 10; i++) {  // 10 PWM cycles
        gpio_write(gpio, GPIO_HIGH);
        usleep(on_time_us);
        gpio_write(gpio, GPIO_LOW);
        usleep(off_time_us);
    }
    
    return 0;
}

// Main test function
int main(void) {
    printf("🔌 GPIO Test Starting...\n");
    printf("=======================\n\n");
    
    // Create GPIO pins
    gpio_t led_pin;
    gpio_t button_pin;
    gpio_t pwm_pin;
    
    // Initialize pins
    gpio_init(&led_pin, 17, GPIO_OUTPUT);
    gpio_init(&button_pin, 27, GPIO_INPUT);
    gpio_init(&pwm_pin, 18, GPIO_OUTPUT);
    
    printf("\n📋 Test 1: Digital Output\n");
    printf("-------------------------\n");
    // Blink LED
    for (int i = 0; i < 5; i++) {
        gpio_write(&led_pin, GPIO_HIGH);
        sleep(1);
        gpio_write(&led_pin, GPIO_LOW);
        sleep(1);
    }
    
    printf("\n📋 Test 2: Digital Input\n");
    printf("------------------------\n");
    // Read button state
    for (int i = 0; i < 3; i++) {
        uint8_t state = gpio_read(&button_pin);
        printf("Button state: %s\n", state ? "PRESSED" : "RELEASED");
        sleep(1);
    }
    
    printf("\n📋 Test 3: PWM Output\n");
    printf("---------------------\n");
    // Test different PWM settings
    gpio_pwm(&pwm_pin, 1000, 25);  // 1kHz, 25% duty
    gpio_pwm(&pwm_pin, 1000, 50);  // 1kHz, 50% duty
    gpio_pwm(&pwm_pin, 1000, 75);  // 1kHz, 75% duty
    
    printf("\n📋 Test 4: Interrupt Simulation\n");
    printf("-------------------------------\n");
    // Simulate interrupt on button pin
    printf("Waiting for interrupt on GPIO %d...\n", button_pin.pin);
    for (int i = 0; i < 5; i++) {
        // Simulate random button press
        if (rand() % 2) {
            button_pin.value = GPIO_HIGH;
            printf("⚡ INTERRUPT: Rising edge detected on GPIO %d\n", button_pin.pin);
        }
        sleep(1);
    }
    
    printf("\n✅ GPIO Test Complete!\n");
    
    return 0;
}
