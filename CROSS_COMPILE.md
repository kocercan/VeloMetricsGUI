# 🔄 Cross-Platform Build Guide

## Linux'tan Windows EXE Oluşturma (Wine ile)

Linux'ta Windows EXE oluşturmak için Wine ve Windows Python gerekir:

### 1. Wine Kurulumu

```bash
# Ubuntu/Debian
sudo apt install wine wine64

# Fedora
sudo dnf install wine
```

### 2. Windows Python Kurulumu (Wine içinde)

```bash
# Python 3.11 Windows installer indir
wget https://www.python.org/ftp/python/3.11.0/python-3.11.0-amd64.exe

# Wine ile kur
wine python-3.11.0-amd64.exe
```

### 3. Dependencies Kurulumu

```bash
wine python -m pip install -r requirements-gui.txt
wine python -m pip uninstall -y opencv-python
wine python -m pip install opencv-python-headless
wine python -m pip install pyinstaller
```

### 4. Build

```bash
wine python -m PyInstaller --clean velometrics_win.spec
```

## Alternatif: GitHub Actions (Önerilen)

`.github/workflows/build.yml` oluştur:

```yaml
name: Build Executables

on:
  push:
    tags:
      - 'v*'

jobs:
  build-windows:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: |
          pip install -r requirements-gui.txt
          pip uninstall -y opencv-python
          pip install opencv-python-headless
          pyinstaller --clean velometrics_win.spec
      - uses: actions/upload-artifact@v3
        with:
          name: VeloMetrics-Windows
          path: dist/VeloMetrics.exe

  build-linux:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: |
          pip install -r requirements-gui.txt
          pip uninstall -y opencv-python
          pip install opencv-python-headless
          pyinstaller --clean velometrics_new.spec
      - run: |
          wget https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
          chmod +x appimagetool-x86_64.AppImage
          mkdir -p VeloMetrics.AppDir/usr/bin
          cp dist/VeloMetrics VeloMetrics.AppDir/usr/bin/
          cp AppRun VeloMetrics.AppDir/
          cp velometrics.desktop VeloMetrics.AppDir/
          touch VeloMetrics.AppDir/velometrics.png
          ARCH=x86_64 ./appimagetool-x86_64.AppImage VeloMetrics.AppDir
      - uses: actions/upload-artifact@v3
        with:
          name: VeloMetrics-Linux
          path: VeloMetrics-x86_64.AppImage
```

## En Kolay Yöntem

**Windows'ta build et:**
- Windows PC'de `build.bat` çalıştır
- `dist\VeloMetrics.exe` oluşur

**Linux'ta build et:**
- Linux'ta `./build.sh` çalıştır
- `VeloMetrics-x86_64.AppImage` oluşur

Her platform kendi executable'ını kendi OS'inde oluşturmalı.
