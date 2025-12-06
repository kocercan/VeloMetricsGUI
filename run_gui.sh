#!/bin/bash
# VeloMetrics GUI Launcher for Linux

echo "🚴 VeloMetrics GUI"
echo "=================="

# Check if running from executable
if [ -f "dist/VeloMetrics" ]; then
    echo "Running from executable..."
    ./dist/VeloMetrics
    exit 0
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found!"
    echo "Please install Python 3.8+ or use the standalone executable"
    exit 1
fi

# Check dependencies
if ! python3 -c "import PyQt5" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip3 install -r requirements-gui.txt
fi

# Run GUI
echo "▶️  Starting VeloMetrics GUI..."
python3 gui_app.py
