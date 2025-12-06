#!/usr/bin/env python3
"""
PyInstaller build script for VeloMetrics
Creates standalone executables for Windows (.exe) and Linux (AppImage)
"""
import PyInstaller.__main__
import sys
import os
import platform

def build_executable():
    """Build standalone executable using PyInstaller"""
    
    system = platform.system()
    
    # Common PyInstaller arguments
    args = [
        'gui_app.py',
        '--name=VeloMetrics',
        '--windowed',  # No console window
        '--onefile',   # Single executable
        '--icon=icon.ico' if os.path.exists('icon.ico') else '',
        
        # Add all Python modules
        '--hidden-import=cv2',
        '--hidden-import=moviepy',
        '--hidden-import=numpy',
        '--hidden-import=gpxpy',
        '--hidden-import=geopy',
        '--hidden-import=tqdm',
        '--hidden-import=PyQt5',
        '--hidden-import=PyQt5.QtCore',
        '--hidden-import=PyQt5.QtGui',
        '--hidden-import=PyQt5.QtWidgets',
        
        # Add project modules
        '--hidden-import=config',
        '--hidden-import=data_handler',
        '--hidden-import=utils',
        '--hidden-import=widgets',
        '--hidden-import=themes',
        '--hidden-import=advanced_config',
        '--hidden-import=messages',
        '--hidden-import=hud_layout',
        
        # Add data files
        '--add-data=themes.py:.',
        '--add-data=config.py:.',
        '--add-data=README.md:.',
        
        # Optimize
        '--clean',
        '--noconfirm',
    ]
    
    # Remove empty strings
    args = [arg for arg in args if arg]
    
    print(f"🔨 Building VeloMetrics for {system}...")
    print(f"📦 PyInstaller arguments: {' '.join(args)}")
    
    PyInstaller.__main__.run(args)
    
    print(f"\n✅ Build complete!")
    print(f"📁 Executable location: dist/VeloMetrics{'exe' if system == 'Windows' else ''}")
    
    if system == 'Linux':
        print("\n📦 To create AppImage:")
        print("   1. Download appimagetool from https://appimage.github.io/")
        print("   2. Create AppDir structure:")
        print("      mkdir -p VeloMetrics.AppDir/usr/bin")
        print("      cp dist/VeloMetrics VeloMetrics.AppDir/usr/bin/")
        print("      cp velometrics.desktop VeloMetrics.AppDir/")
        print("      cp icon.png VeloMetrics.AppDir/")
        print("   3. Run: appimagetool VeloMetrics.AppDir")

if __name__ == '__main__':
    build_executable()
