#!/bin/bash

# AUTOSAR Development Helper - Advanced Tools
# Additional utilities for AUTOSAR development

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR" && pwd)"

# Auto-detect Docker Compose command
if docker compose version &>/dev/null; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &>/dev/null; then
    COMPOSE_CMD="docker-compose"
else
    COMPOSE_CMD="docker compose"  # Default fallback
fi

echo "🛠️  AUTOSAR Advanced Development Tools"
echo "======================================"

# Function to check if containers are running
check_containers() {
    echo "📊 Checking container status..."
    
    containers=("autosar-classic" "can-simulator" "autosar-dashboard")
    all_running=true
    
    for container in "${containers[@]}"; do
        if docker ps --format "table {{.Names}}" | grep -q "^$container$"; then
            echo "✅ $container: Running"
        else
            echo "❌ $container: Not running"
            all_running=false
        fi
    done
    
    if $all_running; then
        echo "🎉 All containers are running!"
        return 0
    else
        echo "⚠️  Some containers are not running. Start with: ./start-autosar.sh"
        return 1
    fi
}

# Function to show detailed system info
system_info() {
    echo "🖥️  System Information:"
    echo "   Host OS: $(uname -s -r)"
    echo "   Architecture: $(uname -m)"
    echo "   Docker Version: $(docker --version 2>/dev/null || echo 'Not available')"
    echo "   Docker Compose: $($COMPOSE_CMD version 2>/dev/null || echo 'Not available')"
    echo ""
    
    if check_containers; then
        echo ""
        echo "📦 Container Details:"
        docker exec -it autosar-classic ./dev-helper.sh info 2>/dev/null || echo "   AUTOSAR container not accessible"
    fi
}

# Function to backup workspace
backup_workspace() {
    timestamp=$(date +%Y%m%d_%H%M%S)
    backup_dir="backups/workspace_$timestamp"
    
    echo "💾 Creating workspace backup..."
    mkdir -p backups
    
    cp -r workspace "$backup_dir"
    cp -r config "$backup_dir/../config_$timestamp"
    
    echo "✅ Backup created: $backup_dir"
    echo "📁 Backup size: $(du -sh "$backup_dir" | cut -f1)"
}

# Function to restore workspace from backup
restore_workspace() {
    echo "📥 Available backups:"
    ls -la backups/ 2>/dev/null || echo "   No backups found"
    
    echo ""
    read -p "Enter backup directory name (e.g., workspace_20250101_120000): " backup_name
    
    if [ -d "backups/$backup_name" ]; then
        echo "🔄 Restoring workspace from $backup_name..."
        rm -rf workspace.old 2>/dev/null
        mv workspace workspace.old 2>/dev/null
        cp -r "backups/$backup_name" workspace
        echo "✅ Workspace restored! Old workspace saved as workspace.old"
    else
        echo "❌ Backup not found: backups/$backup_name"
    fi
}

# Function to clean up development artifacts
cleanup() {
    echo "🧹 Cleaning up development artifacts..."
    
    # Clean workspace builds
    rm -rf workspace/build/*
    rm -rf workspace/logs/*.log
    rm -rf can-logs/*
    
    # Clean Docker artifacts
    docker system prune -f
    
    # Clean Docker Compose artifacts
    $COMPOSE_CMD down --remove-orphans 2>/dev/null || echo "   No compose services to clean"
    
    # Clean example builds
    cd workspace/examples 2>/dev/null && make clean 2>/dev/null
    cd "$PROJECT_ROOT"
    
    echo "✅ Cleanup completed"
}

# Function to run full system test
system_test() {
    echo "🧪 Running AUTOSAR System Tests..."
    
    if ! check_containers; then
        echo "❌ Cannot run tests - containers not running"
        return 1
    fi
    
    echo "1️⃣ Testing AUTOSAR build..."
    docker exec -it autosar-classic ./dev-helper.sh build-all
    
    echo "2️⃣ Testing CAN communication..."  
    docker exec -it autosar-classic ./dev-helper.sh can-send
    sleep 2
    
    echo "3️⃣ Checking logs..."
    docker exec -it autosar-classic ./dev-helper.sh logs | tail -5
    
    echo "4️⃣ Testing web interfaces..."
    curl -s http://localhost:8080 > /dev/null && echo "✅ Dashboard: OK" || echo "❌ Dashboard: Failed"
    curl -s http://localhost:8081 > /dev/null && echo "✅ Debug Server: OK" || echo "❌ Debug Server: Failed" 
    curl -s http://localhost:8082 > /dev/null && echo "✅ CAN Monitor: OK" || echo "❌ CAN Monitor: Failed"
    
    echo "🎯 System test completed!"
}

# Function to generate development report
generate_report() {
    report_file="autosar_dev_report_$(date +%Y%m%d_%H%M%S).txt"
    
    echo "📋 Generating development report: $report_file"
    
    {
        echo "AUTOSAR Development Environment Report"
        echo "======================================="
        echo "Generated: $(date)"
        echo ""
        
        echo "System Information:"
        echo "==================="
        system_info
        echo ""
        
        echo "Container Status:"
        echo "=================="
        check_containers
        echo ""
        
        echo "Workspace Contents:"
        echo "==================="
        find workspace -type f -name "*.c" -o -name "*.h" -o -name "Makefile" | head -20
        echo ""
        
        echo "Build Artifacts:"
        echo "================"
        find workspace -name "simple_ecu*" -type f 2>/dev/null || echo "No build artifacts found"
        echo ""
        
        echo "Recent CAN Logs:"
        echo "================"
        if [ -f "workspace/logs/can_traffic.log" ]; then
            tail -10 workspace/logs/can_traffic.log
        else
            echo "No CAN logs found"
        fi
        
    } > "$report_file"
    
    echo "✅ Report generated: $report_file"
}

# Main menu
main() {
    case $1 in
        "info")
            system_info
            ;;
        "check")
            check_containers
            ;;
        "backup")
            backup_workspace
            ;;
        "restore")
            restore_workspace
            ;;
        "clean")
            cleanup
            ;;
        "test")
            system_test
            ;;
        "report")
            generate_report
            ;;
        *)
            echo "Usage: $0 {info|check|backup|restore|clean|test|report}"
            echo ""
            echo "Commands:"
            echo "  info    - Show detailed system information"
            echo "  check   - Check container status"
            echo "  backup  - Backup workspace and configuration"
            echo "  restore - Restore workspace from backup"
            echo "  clean   - Clean up development artifacts"
            echo "  test    - Run full system test"
            echo "  report  - Generate development report"
            echo ""
            echo "Examples:"
            echo "  $0 info     # Show system information"
            echo "  $0 backup   # Create workspace backup"
            echo "  $0 test     # Run complete system test"
            ;;
    esac
}

# Execute main function
main "$@"