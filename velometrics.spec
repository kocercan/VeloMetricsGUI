# -*- mode: python ; coding: utf-8 -*-
import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all project Python files
datas = []
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.py') and not file.startswith('build') and 'dist' not in root:
            filepath = os.path.join(root, file)
            datas.append((filepath, os.path.dirname(filepath) or '.'))

# Collect imageio metadata and binaries
datas += collect_data_files('imageio')
datas += collect_data_files('imageio_ffmpeg')

# Collect cv2 config and .so files
import cv2
import os as _os
import glob
cv2_dir = _os.path.dirname(cv2.__file__)
for f in ['config.py', 'config-3.py']:
    config_path = _os.path.join(cv2_dir, f)
    if _os.path.exists(config_path):
        datas.append((config_path, 'cv2'))
# Collect cv2 .so files
for so_file in glob.glob(_os.path.join(cv2_dir, '*.so')):
    datas.append((so_file, 'cv2'))

a = Analysis(
    ['gui_app.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'cv2',
        'cv2.cv2',
        'moviepy',
        'moviepy.video.io.VideoFileClip',
        'moviepy.editor',
        'numpy',
        'gpxpy',
        'geopy',
        'tqdm',
        'imageio',
        'imageio_ffmpeg',
        'PyQt5.sip',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'config',
        'data_handler',
        'utils',
        'widgets',
        'themes',
        'advanced_config',
        'messages',
        'hud_layout',
    ] + collect_submodules('imageio') + collect_submodules('imageio_ffmpeg') + collect_submodules('PyQt5'),
    hookspath=['./hooks'],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'scipy'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='VeloMetrics',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
