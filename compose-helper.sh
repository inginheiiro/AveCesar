#!/bin/bash

# Docker Compose Version Detection Helper
# Automatically detects and uses correct docker compose command

# Function to detect docker compose command
detect_compose_command() {
    if docker compose version &>/dev/null; then
        echo "docker compose"
    elif command -v docker-compose &>/dev/null; then
        echo "docker-compose"
    else
        echo ""
    fi
}

# Function to run docker compose with correct command
run_compose() {
    local COMPOSE_CMD=$(detect_compose_command)
    
    if [ -z "$COMPOSE_CMD" ]; then
        echo "❌ Neither 'docker compose' (v2) nor 'docker-compose' (v1) found!"
        echo "   Please install Docker Compose:"
        echo "   - Docker Compose v2: Update Docker Desktop or install docker-compose-plugin"
        echo "   - Docker Compose v1: pip install docker-compose"
        return 1
    fi
    
    echo "🐳 Using: $COMPOSE_CMD"
    $COMPOSE_CMD "$@"
}

# Function to show compose version info
show_compose_info() {
    local COMPOSE_CMD=$(detect_compose_command)
    
    if [ -z "$COMPOSE_CMD" ]; then
        echo "❌ Docker Compose not found"
        return 1
    fi
    
    echo "🐳 Docker Compose Detection:"
    echo "   Command: $COMPOSE_CMD"
    
    if [[ "$COMPOSE_CMD" == "docker compose" ]]; then
        echo "   Version: v2 (recommended)"
        docker compose version
    else
        echo "   Version: v1 (legacy)"
        docker-compose --version
    fi
}

# Main function
main() {
    case "$1" in
        "up")
            shift
            run_compose up "$@"
            ;;
        "down")
            shift  
            run_compose down "$@"
            ;;
        "build")
            shift
            run_compose build "$@"
            ;;
        "logs")
            shift
            run_compose logs "$@"
            ;;
        "ps")
            shift
            run_compose ps "$@"
            ;;
        "exec")
            shift
            run_compose exec "$@"
            ;;
        "version"|"info")
            show_compose_info
            ;;
        *)
            if [ $# -eq 0 ]; then
                echo "🐳 Docker Compose Helper"
                echo "========================"
                show_compose_info
                echo ""
                echo "Usage: $0 <compose-command> [args...]"
                echo ""
                echo "Examples:"
                echo "  $0 up --build -d        # Start services"
                echo "  $0 down                 # Stop services"  
                echo "  $0 logs -f              # Follow logs"
                echo "  $0 ps                   # Show containers"
                echo "  $0 version              # Show version info"
            else
                run_compose "$@"
            fi
            ;;
    esac
}

# Execute main function
main "$@"