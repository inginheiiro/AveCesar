#!/bin/bash

echo "🏗️  AUTOSAR Build Targets - x64 Development Environment"
echo "======================================================="

# Detectar arquitetura do host
HOST_ARCH=$(uname -m)
echo "🖥️  Host Architecture: $HOST_ARCH"

# Função para compilar para x64 (desenvolvimento/teste)
build_x64() {
    echo "🔨 Building for x64 (Development/Testing)..."
    
    cd /workspace/examples
    
    # Makefile para x64
    cat > Makefile.x64 << 'EOF'
# AUTOSAR Example - x64 Native Build
CC = gcc
CFLAGS = -Wall -Wextra -std=c99 -DTARGET_X64 -g
LDFLAGS = -lm -pthread

TARGET = simple_ecu_x64
SOURCES = simple_ecu.c

$(TARGET): $(SOURCES)
	@echo "🔨 Compiling for x64..."
	$(CC) $(CFLAGS) -o $@ $^ $(LDFLAGS)
	@echo "✅ x64 binary ready: $(TARGET)"

clean:
	rm -f $(TARGET)

test: $(TARGET)
	@echo "🧪 Running x64 tests..."
	./$(TARGET) --test

.PHONY: clean test
EOF

    make -f Makefile.x64 clean
    make -f Makefile.x64
    
    if [ -f "simple_ecu_x64" ]; then
        echo "✅ x64 build successful!"
        echo "📁 Binary: $(pwd)/simple_ecu_x64"
        file simple_ecu_x64
    else
        echo "❌ x64 build failed!"
        return 1
    fi
}

# Função para compilar para ARM (target real)
build_arm() {
    echo "🔨 Building for ARM (Target ECU)..."
    
    cd /workspace/examples
    
    # Makefile para ARM
    cat > Makefile.arm << 'EOF'
# AUTOSAR Example - ARM Cross-Compilation
CC = aarch64-none-elf-gcc
CFLAGS = -Wall -Wextra -std=c99 -DTARGET_ARM -mcpu=cortex-a53 -g
LDFLAGS = -nostdlib -nostartfiles

TARGET = simple_ecu_arm.elf
SOURCES = simple_ecu.c

# Linker script para ARM bare-metal
LDSCRIPT = arm_linker.ld

$(TARGET): $(SOURCES) $(LDSCRIPT)
	@echo "🔨 Cross-compiling for ARM..."
	$(CC) $(CFLAGS) -T$(LDSCRIPT) -o $@ $(SOURCES) $(LDFLAGS)
	@echo "✅ ARM binary ready: $(TARGET)"

$(LDSCRIPT):
	@echo "📝 Creating ARM linker script..."
	@cat > $@ << 'LDEOF'
MEMORY
{
    FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 512K
    RAM (rwx)  : ORIGIN = 0x20000000, LENGTH = 64K
}

SECTIONS
{
    .text : { *(.text*) } > FLASH
    .data : { *(.data*) } > RAM AT > FLASH
    .bss  : { *(.bss*) } > RAM
}
LDEOF

clean:
	rm -f $(TARGET) $(LDSCRIPT)

objdump: $(TARGET)
	aarch64-none-elf-objdump -d $(TARGET) > $(TARGET).disasm
	@echo "📋 Disassembly created: $(TARGET).disasm"

.PHONY: clean objdump
EOF

    make -f Makefile.arm clean
    make -f Makefile.arm
    
    if [ -f "simple_ecu_arm.elf" ]; then
        echo "✅ ARM build successful!"
        echo "📁 Binary: $(pwd)/simple_ecu_arm.elf"
        file simple_ecu_arm.elf
        
        # Análise do binário ARM
        echo "🔍 ARM Binary Analysis:"
        aarch64-none-elf-size simple_ecu_arm.elf
        aarch64-none-elf-readelf -h simple_ecu_arm.elf | grep Machine
    else
        echo "❌ ARM build failed!"
        return 1
    fi
}

# Função principal
main() {
    case $1 in
        "x64")
            build_x64
            ;;
        "arm")
            build_arm
            ;;
        "both"|"all"|"")
            build_x64
            echo ""
            build_arm
            ;;
        "clean")
            echo "🧹 Cleaning all builds..."
            cd /workspace/examples
            make -f Makefile.x64 clean 2>/dev/null || true
            make -f Makefile.arm clean 2>/dev/null || true
            rm -f Makefile.x64 Makefile.arm
            echo "✅ Cleanup complete"
            ;;
        "info")
            echo "📊 Build Environment Information:"
            echo "   Host: $(uname -a)"
            echo "   Docker: $(docker --version 2>/dev/null || echo 'N/A')"
            echo ""
            echo "🔧 Available Compilers:"
            echo "   x64 GCC: $(gcc --version | head -1)"
            echo "   ARM GCC: $(aarch64-none-elf-gcc --version 2>/dev/null | head -1 || echo 'Not found')"
            echo ""
            echo "🎯 Supported Targets:"
            echo "   • x64 (Development/Testing on host)"
            echo "   • ARM Cortex-A (Real ECU target)"
            ;;
        *)
            echo "🛠️  AUTOSAR Multi-Target Build System"
            echo ""
            echo "Usage: $0 {x64|arm|both|clean|info}"
            echo ""
            echo "Targets:"
            echo "  x64   - Build for x64 (development/testing)"
            echo "  arm   - Build for ARM (target ECU)"  
            echo "  both  - Build for both architectures"
            echo "  clean - Clean all builds"
            echo "  info  - Show build environment info"
            echo ""
            echo "Examples:"
            echo "  $0 x64    # Quick x64 build for testing"
            echo "  $0 arm    # Cross-compile for ARM ECU"
            echo "  $0 both   # Build both targets"
            ;;
    esac
}

# Executar função principal
main "$@"