@echo off
REM DeepSeek-Ollama Chat Application Launcher
REM This script launches the chat application GUI

echo 🚀 Starting DeepSeek-Ollama Chat...
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo ❌ Virtual environment not found!
    echo Please run setup first or check your installation.
    pause
    exit /b 1
)

REM Activate virtual environment and run the application
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

echo 🎨 Launching GUI with Enhanced Logging...
python -c "import sys; sys.path.insert(0, 'src'); from ui.main_window import ChatWindow; ChatWindow().run()"

echo.
echo 👋 Chat application closed.
pause
