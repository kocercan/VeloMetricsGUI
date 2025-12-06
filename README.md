# 🚴 VeloMetrics - Professional Sports Video Analytics

Transform your cycling videos into professional vlogs with GPS data overlay, heart rate zones, and dynamic metrics visualization.

> ⚠️ **Beta Version:** This is an amateur project under active development. Feedback and contributions are welcome to improve the tool!

---

## 📹 Preview

![Proje Demosu GIF'i](ride.gif)

---

## ✨ Features

- ✅ GPX Track Synchronization
- ✅ Heart Rate Zones (5-zone system)
- ✅ Dynamic Widgets (speed, altitude, cadence, distance, gradient)
- ✅ Rotating Map
- ✅ Elevation Profile Chart
- ✅ Multiple Themes
- ✅ 100% Modular

---

## 🚀 Quick Start

### Prerequisites
- Your video file (MP4, MOV, AVI, etc.)
- GPX file from your GPS device
- **NO Python installation needed!** ✨

### Download & Run (Recommended) 🎨

**1. Download from [Releases](https://github.com/kocercan/VeloMetrics/releases/latest):**
- **Windows:** `VeloMetrics.exe` (~200MB)
- **Linux:** `VeloMetrics-x86_64.AppImage` (~186MB)

**2. Run:**

**Windows:**
```cmd
VeloMetrics.exe
```

**Linux:**
```bash
chmod +x VeloMetrics-x86_64.AppImage
./VeloMetrics-x86_64.AppImage
```

**3. Use GUI:**
1. Select your video and GPX files
2. Configure settings (theme, widgets, user info)
3. Click "Start" and watch the progress!
4. Output video saved in same folder

### Advanced: Command Line (For Developers)

**Prerequisites:**
- Python 3.8+
- Podman or Docker (optional)

**Step 1: Prepare Files**

```bash
# Copy your files to project folder
cp your_video.mp4 VeloMetrics/
cp your_route.gpx VeloMetrics/
cd VeloMetrics
```

**Step 2: Edit config.py**

```python
GPX_DOSYASI = "your_route.gpx"
VIDEO_DOSYASI = "your_video.mp4"
ZAMAN_OFFSET_SANIYE = 0  # GPS time offset in seconds
DEMO_MODU = True         # Test with first 30 seconds
```

**Step 3: Run**

**Direct Python:**
```bash
pip install -r requirements.txt
python video_renderer.py
```

**Using Podman:**
```bash
podman build -t velometrics .
podman run --rm -v "$(pwd):/app:rw,z" --userns=keep-id velometrics python3 video_renderer.py
```

**Using Docker:**
```bash
docker build -t velometrics .
docker run --rm -v "$(pwd):/app" velometrics python3 video_renderer.py
```

---

## ⚙️ Configuration

### Theme Selection

Choose your HUD theme in `config.py`:

```python
SELECTED_THEME = 'sport'  # Choose one below
```

**Available Themes:**
- `'classic'` - Glass effect classic (default)
- `'minimal'` - Background off, white text only
- `'neon'` - Bright neon colors, flat design
- `'retro'` - 80s style retro colors
- `'sport'` - Sports themed racing colors
- `'performance'` - Optimized for maximum render speed

### Widget Control

Enable/disable widgets:

```python
WIDGETS_ENABLED = {
    'altitude': True,           # Elevation
    'distance': True,           # Total distance
    'heart_rate': True,         # Heart rate + zones
    'speed': True,              # Current speed
    'gradient': True,           # Slope/gradient
    'cadence': True,            # Pedaling cadence
    'elevation_profile': True,  # Elevation chart
    'route_map': True,          # GPS map
    'progress_bar': True,       # Progress indicator
}
```

### User Settings

```python
USER_AGE = 35                   # For HR zones calculation
RIDER_WEIGHT_KG = 75            # Your weight
BIKE_WEIGHT_KG = 10             # Bike weight
```

### Time Synchronization

```python
# If GPS starts BEFORE video:
ZAMAN_OFFSET_SANIYE = 430   # GPS starts 430 seconds before video

# If GPS starts AFTER video:
ZAMAN_OFFSET_SANIYE = -120  # GPS starts 120 seconds after video (use negative)
```

---

## 🔧 Troubleshooting

### Executable won't start
**Linux:**
```bash
chmod +x VeloMetrics-x86_64.AppImage
```

**Windows:** Right-click > "Run as administrator"

### "GPX file not found"
- Use "Seç" button to browse files
- Don't type paths manually

### "Video file not found"
- Use "Seç" button to browse files
- Supported: MP4, MOV, AVI

### Rendering too slow
- Enable "Demo Modu (30s)" checkbox
- Test with short clip first
- Disable unused widgets

### GPS data not syncing
- Adjust "Zaman Offset" in GUI
- Positive: GPS starts BEFORE video
- Negative: GPS starts AFTER video
- Example: 420 = GPS starts 7 min before video

---

## 📁 File Structure

```
VeloMetrics/
├── gui_app.py             # GUI Application (RUN THIS)
├── config.py              # All settings
├── data_handler.py        # GPX parser
├── utils.py               # Helper functions
├── widgets.py             # Widget rendering
├── video_renderer.py      # CLI render
├── themes.py              # Theme definitions
├── advanced_config.py     # Advanced settings
├── build.sh / build.bat   # Build scripts
├── BUILD.md               # Build documentation
├── Dockerfile             # Container config
└── requirements.txt       # Dependencies
```

---

## 💡 Tips

1. **Always test with demo mode first**
   - Enable "Demo Mode (30s)" checkbox
   - Renders only first 30 seconds
   - Quick preview before full render

2. **Adjust HR zones to your fitness level**
   - Set your age in user settings
   - Zones calculated automatically (220 - age)

3. **Disable unused widgets for faster rendering**
   - Uncheck widgets you don't need
   - Map and elevation chart are slowest

4. **Time offset tips**
   - Start video, note timestamp
   - Check GPX start time
   - Calculate difference in seconds
   - Enter in "Zaman Offset" field

## 🔨 Building from Source

**For developers only.** Regular users should download from [Releases](https://github.com/kocercan/VeloMetrics/releases).

**Linux:**
```bash
./build.sh
```

**Windows:**
```cmd
build.bat
```

See [BUILD.md](BUILD.md) and [BUILD_WINDOWS.md](BUILD_WINDOWS.md) for details.

---

## 📄 License

MIT License - Free for personal and commercial use.

---

## 📦 Installation

### Download Pre-built Executables (Recommended)

**Latest Release:** [Download from GitHub Releases](https://github.com/kocercan/VeloMetrics/releases/latest)

- **Windows:** `VeloMetrics.exe` (~200MB)
- **Linux:** `VeloMetrics-x86_64.AppImage` (~186MB)

No Python installation required! Just download and run.

### Build from Source

See [BUILD.md](BUILD.md) for developers.

---

## 🔗 Links

- **GitHub:** https://github.com/kocercan/VeloMetrics
- **Releases:** https://github.com/kocercan/VeloMetrics/releases
- **Issues:** https://github.com/kocercan/VeloMetrics/issues
- **Strava:** https://www.strava.com/athletes/30187784

## 💬 Feedback

This is a beta version and your feedback helps improve VeloMetrics! Please report bugs, suggest features, or share your experience via GitHub Issues.

---

**Made with ❤️ for the cycling community** 🚴♂️🎥
