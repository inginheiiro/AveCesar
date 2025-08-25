/*
 * Simple AUTOSAR ECU Example
 * Demonstrates basic AUTOSAR Classic functionality for x64 and ARM targets
 */

#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <unistd.h>
#include <signal.h>

// Basic AUTOSAR type definitions
typedef uint8_t uint8;
typedef uint16_t uint16;
typedef uint32_t uint32;
typedef uint32_t PduIdType;

// Mock AUTOSAR structures for this example
typedef struct {
    uint32_t id;
    uint8_t length;
    uint8_t sdu[8];
} Can_PduType;

typedef struct {
    uint8_t *SduDataPtr;
    uint8_t SduLength;
} PduInfoType;

// Global variables
static volatile int running = 1;
static uint32 task_counter = 0;

// Signal handler for graceful shutdown
void signal_handler(int sig) {
    printf("\n🛑 Received signal %d, shutting down...\n", sig);
    running = 0;
}

// Mock AUTOSAR functions
void Can_Write(uint8_t controller __attribute__((unused)), Can_PduType* pdu) {
    printf("📤 CAN Message sent: ID=0x%03X, DLC=%d, Data=", pdu->id, pdu->length);
    for (int i = 0; i < pdu->length; i++) {
        printf("%02X ", pdu->sdu[i]);
    }
    printf("\n");
}

void CanIf_RxIndication(PduIdType RxPduId, const PduInfoType* PduInfoPtr) {
    printf("📥 CAN Message received: ID=0x%03X, Len=%d\n", 
           (unsigned int)RxPduId, PduInfoPtr->SduLength);
}

// Mock OS functions
void StartOS(int mode) {
    printf("🚀 AUTOSAR OS Starting in mode %d...\n", mode);
}

void TerminateTask(void) {
    // In real AUTOSAR, this would terminate the current task
    // Here we just simulate task completion
}

// Application Task (simulates AUTOSAR Runnable)
void MainTask(void) {
    printf("⚙️  AUTOSAR ECU Running - Counter: %d\n", task_counter++);
    
    // Send CAN message every 10 cycles (simulates 1 second at 100ms cycle)
    if (task_counter % 10 == 0) {
        Can_PduType pdu;
        pdu.id = 0x123;
        pdu.length = 8;
        pdu.sdu[0] = task_counter & 0xFF;
        pdu.sdu[1] = (task_counter >> 8) & 0xFF;
        pdu.sdu[2] = 0xDE;
        pdu.sdu[3] = 0xAD;
        pdu.sdu[4] = 0xBE;
        pdu.sdu[5] = 0xEF;
        pdu.sdu[6] = 0x12;
        pdu.sdu[7] = 0x34;
        
        Can_Write(0, &pdu);
    }
    
    // Simulate receiving a CAN message occasionally
    if (task_counter % 25 == 0) {
        PduInfoType pdu_info;
        uint8_t dummy_data[8] = {0x02, 0x01, 0x0C, 0x00, 0x00, 0x00, 0x00, 0x00};
        pdu_info.SduDataPtr = dummy_data;
        pdu_info.SduLength = 8;
        
        CanIf_RxIndication(0x7E0, &pdu_info);
    }
    
    TerminateTask();
}

// Fast Task (simulates high-priority runnable)
void FastTask(void) {
    static uint32 fast_counter = 0;
    fast_counter++;
    
    if (fast_counter % 100 == 0) {
        printf("⚡ Fast Task - Counter: %d (every 1s)\n", fast_counter);
    }
}

// Main function
int main(void) {
    printf("🚗 AUTOSAR Simple ECU Starting...\n");
    
#ifdef TARGET_X64
    printf("🖥️  Target: x64 (Development/Testing)\n");
#elif defined(TARGET_ARM)
    printf("📱 Target: ARM (Production ECU)\n");
#else
    printf("❓ Target: Unknown\n");
#endif
    
    printf("📋 System Information:\n");
    printf("   Task Cycle: 100ms (MainTask)\n");
    printf("   Fast Cycle: 10ms (FastTask)\n");
    printf("   CAN Bus: Virtual (vcan0)\n");
    printf("\n");
    
    // Setup signal handlers
    signal(SIGINT, signal_handler);
    signal(SIGTERM, signal_handler);
    
    // Initialize AUTOSAR OS (mock)
    StartOS(1); // OSDEFAULTAPPMODE = 1
    
    printf("✅ AUTOSAR ECU initialized successfully!\n");
    printf("💡 Press Ctrl+C to stop\n\n");
    
    // Main execution loop (simulates AUTOSAR OS scheduler)
    while (running) {
        // MainTask every 100ms
        MainTask();
        
        // FastTask every 10ms (run 10 times per MainTask cycle)
        for (int i = 0; i < 10 && running; i++) {
            FastTask();
            usleep(10000); // 10ms
        }
        
        // Additional sleep to complete 100ms cycle
        if (running) {
            usleep(0); // Fine-tune if needed
        }
    }
    
    printf("\n🔚 AUTOSAR ECU stopped gracefully\n");
    printf("📊 Final Statistics:\n");
    printf("   Main Task Cycles: %d\n", task_counter);
    printf("   Runtime: ~%d seconds\n", task_counter / 10);
    printf("   CAN Messages Sent: %d\n", task_counter / 10);
    
    return 0;
}
