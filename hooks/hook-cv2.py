from PyInstaller.utils.hooks import collect_submodules

# Exclude cv2 Qt plugins to avoid conflicts with PyQt5
excludedimports = ['cv2.qt']
