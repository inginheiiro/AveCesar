@echo off
REM AUTOSAR Development Stack - Windows Batch Script
REM Equivalent to start-autosar.sh for Windows users

echo.
echo 🚗 AUTOSAR Development Stack - KISS Solution (Windows)
echo =======================================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    echo    Download from: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM Check for Docker Compose (v2 preferred, v1 fallback)
docker compose version >nul 2>&1
if not errorlevel 1 (
    echo ✅ Using Docker Compose v2: docker compose
    set COMPOSE_CMD=docker compose
) else (
    docker-compose --version >nul 2>&1
    if not errorlevel 1 (
        echo ✅ Using Docker Compose v1: docker-compose ^(legacy^)
        echo 💡 Consider upgrading to Docker Compose v2 ^(docker compose^)
        set COMPOSE_CMD=docker-compose
    ) else (
        echo ❌ Docker Compose not found!
        echo    Please install Docker Compose:
        echo    • Recommended: Docker Compose v2 ^(docker compose^)
        echo    • Alternative: Docker Compose v1 ^(docker-compose^)
        pause
        exit /b 1
    )
)

REM Create directory structure
echo 📁 Creating directory structure...
if not exist workspace\src mkdir workspace\src
if not exist workspace\build mkdir workspace\build
if not exist workspace\config mkdir workspace\config
if not exist workspace\logs mkdir workspace\logs
if not exist workspace\examples mkdir workspace\examples
if not exist can-logs mkdir can-logs
if not exist config mkdir config

REM Check available ports
echo 🔍 Checking system requirements...
netstat -an | findstr ":9080" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️  Warning: Port 9080 is already in use
)

netstat -an | findstr ":9081" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️  Warning: Port 9081 is already in use
)

netstat -an | findstr ":9082" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️  Warning: Port 9082 is already in use
)

echo.
echo 🚀 Starting AUTOSAR Development Stack...
echo.

REM Build and start services
%COMPOSE_CMD% up --build -d

REM Wait for services to start
echo ⏳ Waiting for services to start...
timeout /t 15 /nobreak >nul

REM Check service status
echo 📊 Service Status:
%COMPOSE_CMD% ps

echo.
echo ✅ AUTOSAR Development Stack is ready!
echo.
echo 🌐 Access Points:
echo   📱 Main Dashboard:    http://localhost:9080
echo   🔧 AUTOSAR Debug:     http://localhost:9081  
echo   📊 CAN Monitor:       http://localhost:9082
echo.
echo 💻 Quick Commands:
echo   🔨 Build example:     docker exec -it autosar-classic ./dev-helper.sh build
echo   📤 Send CAN message:  docker exec -it autosar-classic ./dev-helper.sh can-send
echo   👀 Monitor CAN:       docker exec -it autosar-classic ./dev-helper.sh can-monitor
echo   📋 View logs:         docker exec -it autosar-classic ./dev-helper.sh logs
echo.
echo 🛠️  Enter development environment:
echo      docker exec -it autosar-classic bash
echo.
echo 🛑 To stop the stack:
echo      %COMPOSE_CMD% down
echo.
echo 🌟 Opening dashboard in browser...
start http://localhost:9080

echo.
echo Happy AUTOSAR development! 🚗✨
echo.
pause