# Simple AUTOSAR Example Makefile

CC = gcc
CFLAGS = -Wall -Wextra -std=c99 -I$(AUTOSAR_ROOT)/include
LDFLAGS = -lm

TARGET = simple_ecu
SOURCES = simple_ecu.c

$(TARGET): $(SOURCES)
	$(CC) $(CFLAGS) -o $@ $^ $(LDFLAGS)

clean:
	rm -f $(TARGET)

.PHONY: clean
