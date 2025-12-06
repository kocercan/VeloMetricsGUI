# 🪟 Windows EXE Build Instructions

## Prerequisites

1. **Python 3.8+** installed
2. **Git Bash** or **PowerShell** (for running commands)

## Quick Build

### Option 1: Using build.bat (Recommended)

```cmd
build.bat
```

This will:
- Check Python installation
- Uninstall opencv-python (if exists)
- Install opencv-python-headless
- Install all dependencies
- Build VeloMetrics.exe

### Option 2: Manual Build

```cmd
# Install dependencies
pip uninstall -y opencv-python
pip install opencv-python-headless
pip install -r requirements-gui.txt

# Build
pyinstaller --clean velometrics_win.spec
```

## Output

- **Executable:** `dist\VeloMetrics.exe`
- **Size:** ~180-200 MB (single file)

## Test

```cmd
dist\VeloMetrics.exe
```

## Important Notes

1. ✅ Uses `opencv-python-headless` (no Qt conflicts)
2. ✅ All dependencies bundled in single EXE
3. ✅ No console window (GUI only)
4. ✅ All metadata included (imageio, moviepy)

## Troubleshooting

### "Python not found"
- Install Python from python.org
- Add Python to PATH during installation

### "Module not found" errors
- Run: `pip install -r requirements-gui.txt`
- Make sure opencv-python-headless is installed

### Build fails
- Delete `build` and `dist` folders
- Run `build.bat` again

## Distribution

The `VeloMetrics.exe` file is standalone and can be:
- Copied to any Windows PC
- Shared with users
- No Python installation needed on target PC

---

**Built with ❤️ for Windows users** 🪟
