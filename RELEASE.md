# 📦 GitHub Release Oluşturma Rehberi

## Adım 1: Tag Oluştur

```bash
# Versiyon numarası belirle (örn: v1.0.0)
git tag -a v1.0.0 -m "Release v1.0.0 - First stable release"
git push origin v1.0.0
```

## Adım 2: GitHub'da Release Oluştur

### Web Arayüzü ile:

1. **GitHub repo'ya git:** https://github.com/kocercan/VeloMetrics

2. **Releases sekmesine tıkla** (sağ tarafta)

3. **"Create a new release"** butonuna tıkla

4. **Tag seç:** Dropdown'dan `v1.0.0` seç

5. **Release başlığı:** `VeloMetrics v1.0.0`

6. **Açıklama yaz:**
```markdown
## 🚴 VeloMetrics v1.0.0

Professional sports video analytics tool for cyclists.

### ✨ Features
- GPS track synchronization
- Heart rate zones visualization
- Dynamic widgets (speed, altitude, cadence, etc.)
- Rotating map with elevation profile
- Multiple themes
- 100% modular design

### 📥 Downloads

**Windows:**
- Download `VeloMetrics.exe` (~200MB)
- Double-click to run
- No installation needed

**Linux:**
- Download `VeloMetrics-x86_64.AppImage` (~186MB)
- Make executable: `chmod +x VeloMetrics-x86_64.AppImage`
- Run: `./VeloMetrics-x86_64.AppImage`

### 📋 Requirements
- Video file (MP4, MOV, AVI)
- GPX file from GPS device
- No Python installation needed!

### 🐛 Bug Reports
Report issues at: https://github.com/kocercan/VeloMetrics/issues

---
Made with ❤️ for the cycling community 🚴♂️
```

7. **Dosyaları ekle:**
   - "Attach binaries" alanına sürükle-bırak:
     - `VeloMetrics.exe` (Windows'ta build edilmiş)
     - `VeloMetrics-x86_64.AppImage` (Linux'ta build edilmiş)

8. **"Publish release"** butonuna tıkla

## Adım 3: Otomatik Release (GitHub Actions)

`.github/workflows/release.yml` oluştur:

```yaml
name: Build and Release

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
      - name: Install dependencies
        run: |
          pip install -r requirements-gui.txt
          pip uninstall -y opencv-python
          pip install opencv-python-headless
      - name: Build
        run: pyinstaller --clean velometrics_win.spec
      - name: Upload artifact
        uses: actions/upload-artifact@v3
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
      - name: Install dependencies
        run: |
          pip install -r requirements-gui.txt
          pip uninstall -y opencv-python
          pip install opencv-python-headless
      - name: Build executable
        run: python -m PyInstaller --clean velometrics_new.spec
      - name: Build AppImage
        run: |
          wget https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
          chmod +x appimagetool-x86_64.AppImage
          mkdir -p VeloMetrics.AppDir/usr/bin
          cp dist/VeloMetrics VeloMetrics.AppDir/usr/bin/
          cp AppRun VeloMetrics.AppDir/
          cp velometrics.desktop VeloMetrics.AppDir/
          touch VeloMetrics.AppDir/velometrics.png
          ARCH=x86_64 ./appimagetool-x86_64.AppImage VeloMetrics.AppDir
      - name: Upload artifact
        uses: actions/upload-artifact@v3
        with:
          name: VeloMetrics-Linux
          path: VeloMetrics-x86_64.AppImage

  release:
    needs: [build-windows, build-linux]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v3
      - name: Create Release
        uses: softprops/action-gh-release@v1
        with:
          files: |
            VeloMetrics-Windows/VeloMetrics.exe
            VeloMetrics-Linux/VeloMetrics-x86_64.AppImage
          body: |
            ## VeloMetrics Release
            
            Download the appropriate file for your platform:
            - Windows: VeloMetrics.exe
            - Linux: VeloMetrics-x86_64.AppImage
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

## Kullanım

### Manuel Release:
```bash
# 1. Build yap (her platformda)
./build.sh          # Linux
build.bat           # Windows

# 2. Tag oluştur
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0

# 3. GitHub'da release oluştur ve dosyaları ekle
```

### Otomatik Release (GitHub Actions):
```bash
# Sadece tag push et, geri kalanı otomatik
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0

# GitHub Actions otomatik olarak:
# - Windows'ta build eder
# - Linux'ta build eder
# - Release oluşturur
# - Dosyaları ekler
```

## Sonraki Versiyonlar

```bash
# Versiyon numarasını artır
git tag -a v1.0.1 -m "Bug fixes"
git push origin v1.0.1

# Yeni release oluştur ve güncellenmiş dosyaları ekle
```

## İpuçları

1. **Semantic Versioning kullan:** v1.0.0, v1.0.1, v1.1.0, v2.0.0
2. **Changelog ekle:** Her release'de ne değişti açıkla
3. **Pre-release işaretle:** Beta versiyonlar için "This is a pre-release" seç
4. **Dosya boyutlarını belirt:** Kullanıcılar indirme boyutunu bilmeli
5. **SHA256 checksum ekle:** Güvenlik için dosya hash'lerini paylaş

## Checksum Oluşturma

```bash
# Linux
sha256sum VeloMetrics-x86_64.AppImage

# Windows (PowerShell)
Get-FileHash VeloMetrics.exe -Algorithm SHA256
```

Release açıklamasına ekle:
```
### Checksums (SHA256)
- VeloMetrics.exe: abc123...
- VeloMetrics-x86_64.AppImage: def456...
```
