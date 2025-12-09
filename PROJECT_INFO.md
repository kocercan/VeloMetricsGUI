# VeloMetrics - Project Information

## 📋 Project Overview
VeloMetrics is a professional sports video analytics tool for cyclists. It overlays GPS data, heart rate zones, and dynamic metrics on cycling videos.

## 🔧 Technical Stack

### Python Version
- **Python 3.12** (primary development)
- Minimum: Python 3.8+

### Core Dependencies
```
opencv-python-headless==4.12.0  # Headless to avoid Qt conflicts
moviepy                          # Video processing
imageio                          # Video I/O
imageio-ffmpeg                   # FFmpeg backend
numpy                            # Numerical operations
gpxpy                            # GPX file parsing
geopy                            # Geographic calculations
tqdm                             # Progress bars
PyQt5                            # GUI framework
PyQt5-sip                        # PyQt5 bindings
pyinstaller                      # Executable building
```

### Key Files
- `gui_app.py` - Main GUI application (PyQt5)
- `video_renderer.py` - CLI video renderer
- `config.py` - Configuration settings
- `data_handler.py` - GPX data processing
- `hud_layout.py` - HUD rendering logic
- `widgets.py` - Widget drawing functions
- `utils.py` - Utility functions (icons, gradients)
- `themes.py` - Theme definitions
- `translations.py` - Multi-language support (EN/TR)
- `velometrics_new.spec` - PyInstaller build configuration

## 🏗️ Build System

### Linux (AppImage)
```bash
./build.sh
```
- Output: `VeloMetrics-x86_64.AppImage` (~188MB)
- Uses: `velometrics_new.spec`
- Includes: `onizleme.png` (preview background)

### Windows (EXE)
```bash
build.bat
```
- Output: `VeloMetrics.exe` (~200MB)
- Uses: `velometrics_win.spec`

### Build Requirements
- PyInstaller hooks in `hooks/` directory:
  - `hook-imageio.py`
  - `hook-imageio_ffmpeg.py`
- AppRun script for AppImage
- velometrics.desktop for Linux integration

## 🎨 GUI Features

### Language Support
- English (EN) - Default
- Turkish (TR)
- Managed by `translations.py`

### Unit Systems
- Metric (km, kg)
- Imperial (mi, lb)
- Automatic conversion: 1 kg = 2.20462 lb

### Widget System
**Left Column:**
1. Altitude
2. Distance
3. Gradient

**Right Column:**
1. Speed
2. Heart Rate (with zones)
3. Power
4. Cadence

**Bottom:**
- Elevation Profile (left)
- Route Map (right, with navigation arrow)
- Progress Bar (center)

### Theme System
Available themes in `themes.py`:
- classic (default)
- minimal
- neon
- retro
- sport
- performance

## 🔑 Important Technical Details

### OpenCV Configuration
- **MUST use opencv-python-headless** to avoid Qt plugin conflicts
- PyQt5 and OpenCV Qt plugins conflict if both present
- Headless version has no GUI dependencies

### PyInstaller Configuration
- Uses `copy_metadata()` for imageio packages
- Collects all submodules: imageio, imageio_ffmpeg, PyQt5, moviepy, cv2
- Excludes: tkinter, matplotlib, scipy, pandas
- Console mode: True (for debugging)
- UPX: False (disabled for stability)

### Power Calculation
- Strava-like power estimation
- Formula: P = (F_gravity + F_rolling + F_aero) × velocity
- Smoothing: Exponential moving average (window=15)
- Config: `POWER_CONFIG` in config.py

### Data Processing
- GPX parsing with gpxpy
- Interpolation for video frame alignment
- Heart rate zones: 5-zone system based on age (220 - age)
- Gradient calculation from elevation changes

## 🐛 Known Issues & Solutions

### Issue: "no package metadata found for imageio"
**Solution:** Use `copy_metadata()` in spec file + custom hooks

### Issue: Qt plugin conflicts
**Solution:** Use opencv-python-headless + environment variables in AppRun

### Issue: Power values jumping
**Solution:** Increased smoothing window from 5 to 15, use exponential moving average

### Issue: Preview not showing
**Solution:** Include onizleme.png in AppImage usr/share/ directory

## 📂 File Structure
```
VeloMetrics/
├── gui_app.py              # Main GUI (PyQt5)
├── video_renderer.py       # CLI renderer
├── config.py               # Configuration
├── data_handler.py         # GPX processing
├── hud_layout.py           # HUD rendering
├── widgets.py              # Widget drawing
├── utils.py                # Utilities
├── themes.py               # Theme system
├── translations.py         # i18n support
├── velometrics_new.spec    # Linux build config
├── velometrics_win.spec    # Windows build config
├── build.sh                # Linux build script
├── build.bat               # Windows build script
├── AppRun                  # AppImage entry point
├── velometrics.desktop     # Linux desktop entry
├── onizleme.png            # Preview background
├── hooks/                  # PyInstaller hooks
│   ├── hook-imageio.py
│   └── hook-imageio_ffmpeg.py
└── requirements-gui.txt    # Dependencies
```

## 🚀 Development Workflow

### Testing Changes
```bash
python3.12 gui_app.py  # Test GUI directly
```

### Building (One-Line Command)
```bash
python3.12 -m PyInstaller --clean velometrics_new.spec 2>&1 | tail -2 && rm -rf VeloMetrics.AppDir VeloMetrics-x86_64.AppImage && mkdir -p VeloMetrics.AppDir/usr/bin VeloMetrics.AppDir/usr/share && cp dist/VeloMetrics VeloMetrics.AppDir/usr/bin/ && cp onizleme.png VeloMetrics.AppDir/usr/share/ && cp AppRun VeloMetrics.AppDir/ && chmod +x VeloMetrics.AppDir/AppRun && cp velometrics.desktop VeloMetrics.AppDir/ && cp onizleme.png VeloMetrics.AppDir/velometrics.png && export ARCH=x86_64 && ./appimagetool-x86_64.AppImage -n VeloMetrics.AppDir 2>&1 | tail -1 && chmod +x VeloMetrics-x86_64.AppImage && ls -lh VeloMetrics-x86_64.AppImage
```

This command:
1. Builds with PyInstaller
2. Creates AppImage directory structure
3. Copies all necessary files
4. Packages into AppImage
5. Shows final file size

## 📝 Code Style
- Python 3.12 syntax
- Type hints where applicable
- Docstrings for functions
- Config-driven design
- Modular widget system

## 🔄 Recent Changes
- Added multi-language support (EN/TR)
- Added unit system (Metric/Imperial)
- Fixed power icon visibility
- Improved preview system with real widget rendering
- Fixed OpenCV Qt conflicts with headless version
- Enhanced power calculation smoothing

## 📞 Support
- GitHub: https://github.com/kocercan/VeloMetrics
- Issues: https://github.com/kocercan/VeloMetrics/issues
- Strava: https://www.strava.com/athletes/30187784

---
**Last Updated:** 2024-12-07
**Version:** Beta
**Maintainer:** @kocercan
