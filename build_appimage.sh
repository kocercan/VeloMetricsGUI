#!/bin/bash
# ================================================================
#  VeloMetrics AppImage Build Script
#  Otomatik AppImage oluşturma scripti
# ================================================================

set -e  # Hata durumunda dur

echo "🔨 VeloMetrics AppImage Build Script"
echo "====================================="
echo ""

# 1. PyInstaller ile executable oluştur
echo "📦 Building executable with PyInstaller..."
python3.12 -m PyInstaller --clean velometrics_new.spec 2>&1 | tail -2

if [ ! -f "dist/VeloMetrics" ]; then
    echo "❌ PyInstaller build failed!"
    exit 1
fi
echo "✅ Executable created"

# 2. Eski AppImage yapılarını temizle
echo "🗑️  Cleaning old AppImage files..."
rm -rf VeloMetrics.AppDir VeloMetrics-x86_64.AppImage

# 3. AppDir yapısı oluştur
echo "📁 Creating AppDir structure..."
mkdir -p VeloMetrics.AppDir/usr/bin VeloMetrics.AppDir/usr/share

# 4. Dosyaları kopyala
echo "📋 Copying files..."
cp dist/VeloMetrics VeloMetrics.AppDir/usr/bin/
cp onizleme.png VeloMetrics.AppDir/usr/share/
cp AppRun VeloMetrics.AppDir/
chmod +x VeloMetrics.AppDir/AppRun
cp velometrics.desktop VeloMetrics.AppDir/
cp onizleme.png VeloMetrics.AppDir/velometrics.png

# 5. AppImage oluştur
echo "🔨 Building AppImage..."
export ARCH=x86_64
./appimagetool-x86_64.AppImage -n VeloMetrics.AppDir 2>&1 | tail -1

if [ ! -f "VeloMetrics-x86_64.AppImage" ]; then
    echo "❌ AppImage creation failed!"
    exit 1
fi

chmod +x VeloMetrics-x86_64.AppImage

# 6. Sonuç
echo ""
echo "✅ Build completed successfully!"
echo "====================================="
ls -lh VeloMetrics-x86_64.AppImage
echo ""
echo "🚀 To run: ./VeloMetrics-x86_64.AppImage"
