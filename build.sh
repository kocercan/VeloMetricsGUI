#!/bin/bash
# VeloMetrics Build Script for Linux

echo "🔨 VeloMetrics Build Script"
echo "=========================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found! Please install Python 3.8+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip3 install -r requirements-gui.txt

# Ensure imageio resources are downloaded
echo ""
echo "📥 Downloading imageio-ffmpeg binaries..."
python3 -c "import imageio_ffmpeg; print('✅ imageio-ffmpeg ready')"

# Build executable
echo ""
echo "🔨 Building executable..."
python3 -m PyInstaller --clean velometrics_new.spec

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Build successful!"
    echo "📁 Executable: dist/VeloMetrics"
    
    # Ask for AppImage
    echo ""
    read -p "📦 Create AppImage? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Check appimagetool
        if [ ! -f "appimagetool-x86_64.AppImage" ]; then
            echo "📥 Downloading appimagetool..."
            wget -q https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
            chmod +x appimagetool-x86_64.AppImage
        fi
        
        # Create AppDir
        echo "📦 Creating AppDir structure..."
        mkdir -p VeloMetrics.AppDir/usr/bin
        cp dist/VeloMetrics VeloMetrics.AppDir/usr/bin/
        cp velometrics.desktop VeloMetrics.AppDir/
        
        # Create AppImage
        echo "🔨 Building AppImage..."
        ARCH=x86_64 ./appimagetool-x86_64.AppImage VeloMetrics.AppDir
        
        if [ $? -eq 0 ]; then
            echo ""
            echo "✅ AppImage created successfully!"
            echo "📁 File: VeloMetrics-x86_64.AppImage"
            chmod +x VeloMetrics-x86_64.AppImage
        else
            echo "❌ AppImage creation failed"
        fi
    fi
else
    echo "❌ Build failed!"
    exit 1
fi

echo ""
echo "🎉 Done!"
