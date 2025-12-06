from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = collect_data_files('imageio_ffmpeg')
hiddenimports = collect_submodules('imageio_ffmpeg')
