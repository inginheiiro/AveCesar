# Makefile for Hardware Tests

CC = gcc
CFLAGS = -Wall -Wextra -std=c99 -g
LDFLAGS = -lm -pthread

# Test programs
TESTS = gpio_test i2c_test uart_test sensor_test can_test

# Default target
all: $(TESTS)

# GPIO test
gpio_test: gpio_test.c
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

# I2C test
i2c_test: i2c_test.c
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

# UART test
uart_test: uart_test.c
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

# Sensor test
sensor_test: sensor_test.c
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

# CAN test
can_test: can_test.c
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

# Run all tests
test: all
	@echo "🧪 Running Hardware Tests..."
	@echo "=========================="
	@./gpio_test
	@echo ""
	@./i2c_test
	@echo ""

# Clean build artifacts
clean:
	rm -f $(TESTS) *.o

.PHONY: all test clean
