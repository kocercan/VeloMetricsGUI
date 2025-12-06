# Custom hook to prevent cv2 Qt conflicts
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, get_module_file_attribute
import os

# Get cv2 path
cv2_path = os.path.dirname(get_module_file_attribute('cv2'))

# Include config files
datas = [
    (os.path.join(cv2_path, 'config.py'), 'cv2'),
    (os.path.join(cv2_path, 'config-3.py'), 'cv2'),
]

binaries = collect_dynamic_libs('cv2', search_patterns=['*.so*', '*.dll', '*.dylib'])
hiddenimports = ['numpy', 'numpy.core._multiarray_umath']
excludedimports = ['cv2.qt']
