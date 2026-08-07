@echo off
REM DeepSea Vision - Local Development Setup & Run Script

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║      DeepSea Vision - Local Development Setup              ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check if Python is available
echo Checking for Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found in PATH
    echo Please install Python 3.9+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

REM Check if Node.js is available
echo Checking for Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found in PATH
    echo Please install Node.js 16+ from https://nodejs.org/
    echo.
    pause
    exit /b 1
)

echo ✓ Python and Node.js found
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install Python dependencies
echo Installing Python dependencies...
pip install -r requirements.txt
echo ✓ Python dependencies installed
echo.

REM Install frontend dependencies
echo Installing Node.js dependencies...
cd frontend
call npm install
cd ..
echo ✓ Node.js dependencies installed
echo.

REM Copy environment template if .env doesn't exist
if not exist "configs\.env" (
    echo Creating .env file from template...
    copy configs\.env.example configs\.env
    echo ✓ .env file created (configure as needed)
    echo.
)

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║        ✓ Setup Complete - Ready to Run                     ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

echo To start the system:
echo.
echo 1. Backend (Terminal 1):
echo    cd backend
echo    uvicorn main:app --reload --host 0.0.0.0 --port 8000
echo.
echo 2. Frontend (Terminal 2):
echo    cd frontend
echo    npm start
echo.
echo 3. Open browser:
echo    http://localhost:3000
echo.
echo.
pause
