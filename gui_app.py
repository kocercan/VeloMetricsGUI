#!/usr/bin/env python3
import sys
import os
import json
from pathlib import Path

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QLineEdit, 
                             QComboBox, QCheckBox, QProgressBar, QFileDialog,
                             QGroupBox, QSpinBox, QDoubleSpinBox, QGridLayout, QScrollArea)
from PyQt5.QtCore import QThread, pyqtSignal, Qt, QTimer
from PyQt5.QtGui import QFont, QPixmap, QImage
from datetime import datetime
from translations import get_text

# Pre-check all dependencies before GUI loads
MODULES_AVAILABLE = True
IMPORT_ERROR = ""

try:
    import cv2
    import numpy as np
    import imageio
    import imageio_ffmpeg
    from moviepy import VideoFileClip
    import gpxpy
    from geopy.distance import geodesic
    from data_handler import DataHandler
    from hud_layout import render_unified_hud
    from utils import clear_gradient_cache
    import config
except ImportError as e:
    MODULES_AVAILABLE = False
    IMPORT_ERROR = str(e)

class RenderThread(QThread):
    progress = pyqtSignal(int, float)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    
    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        self.paused = False
        self.stopped = False
        self.preview_frame = None
        
    def run(self):
        try:
            print("[RENDER] Starting render thread...", flush=True)
            if not MODULES_AVAILABLE:
                err_msg = f"Module import error: {IMPORT_ERROR}"
                print(f"[RENDER ERROR] {err_msg}", flush=True)
                self.error.emit(err_msg)
                return
            
            # Update config
            config.GPX_DOSYASI = self.settings['gpx_file']
            config.VIDEO_DOSYASI = self.settings['video_file']
            config.SELECTED_THEME = self.settings['theme']
            config.ZAMAN_OFFSET_SANIYE = self.settings['time_offset']
            config.USER_AGE = self.settings['user_age']
            config.RIDER_WEIGHT_KG = self.settings['rider_weight']
            config.BIKE_WEIGHT_KG = self.settings['bike_weight']
            config.USER_FTP = self.settings.get('ftp', None)
            config.POWER_ZONES = config.calculate_power_zones(config.USER_FTP)
            config.DEMO_MODU = self.settings['demo_mode']
            config.WIDGETS_ENABLED = self.settings['widgets']
            
            # Reload theme
            from themes import get_theme
            current_theme = get_theme(config.SELECTED_THEME)
            config.COLORS = current_theme['colors']
            config.OPACITY = current_theme['opacity']
            config.PANEL_BG_ENABLED = current_theme['panel_bg_enabled']
            
            # Load video and GPX
            print(f"[RENDER] Loading video: {config.VIDEO_DOSYASI}", flush=True)
            clip = VideoFileClip(config.VIDEO_DOSYASI)
            print(f"[RENDER] Loading GPX: {config.GPX_DOSYASI}", flush=True)
            data_handler = DataHandler(config.GPX_DOSYASI, config.ZAMAN_OFFSET_SANIYE)
            
            W, H = int(clip.size[0]), int(clip.size[1])
            fps = clip.fps
            
            # Calculate start and end times
            start_time = self.settings.get('start_time', 0)
            if self.settings['demo_mode']:
                duration = min(self.settings.get('demo_duration', 30), clip.duration - start_time)
            else:
                end_time = self.settings.get('end_time', clip.duration)
                duration = min(end_time, clip.duration) - start_time
            
            # Output file
            output_file = self.settings.get('output_file', f"vlog_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
            
            # Create VideoWriter
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_file, fourcc, fps, (W, H))
            
            # Generate summary screen if enabled
            show_summary = self.settings.get('show_summary', True)
            summary_duration = 10 if show_summary else 0
            summary_frames = 0
            summary_screen = None
            
            if show_summary:
                from summary import draw_summary_screen
                gender = self.settings.get('gender', 'male')
                summary_screen = draw_summary_screen(W, H, data_handler, duration, config.RIDER_WEIGHT_KG, gender)
                summary_frames = int(summary_duration * fps)
            
            total_frames = int(duration * fps)
            hud_cache = {'t': -9999.0, 'bgr': None, 'alpha': None}
            
            # Render video frames
            for frame_idx in range(total_frames):
                if self.stopped:
                    break
                    
                while self.paused and not self.stopped:
                    self.msleep(100)
                
                t_sec = start_time + (frame_idx / fps)
                frame_rgb = clip.get_frame(t_sec)
                img_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
                
                data = data_handler.get_data(t_sec)
                print(f"[RENDER] Frame {frame_idx}: data keys = {list(data.keys())}", flush=True)
                hud_bgr, hud_alpha = render_unified_hud(img_bgr, data, data_handler, t_sec)
                
                if hud_alpha is not None and hud_bgr is not None:
                    a3 = np.dstack([hud_alpha, hud_alpha, hud_alpha])
                    composed = (img_bgr.astype(np.float32) * (1.0 - a3) + 
                               hud_bgr.astype(np.float32) * a3)
                    composed = np.clip(composed, 0, 255).astype(np.uint8)
                else:
                    composed = img_bgr
                
                out.write(composed)
                
                progress_pct = int((frame_idx + 1) / (total_frames + summary_frames) * 100)
                render_fps = fps if frame_idx == 0 else (frame_idx + 1) / (frame_idx / fps)
                self.progress.emit(progress_pct, render_fps)
            
            # Render summary frames if enabled
            if show_summary and summary_screen is not None:
                for frame_idx in range(summary_frames):
                    if self.stopped:
                        break
                        
                    while self.paused and not self.stopped:
                        self.msleep(100)
                    
                    out.write(summary_screen)
                    
                    progress_pct = int((total_frames + frame_idx + 1) / (total_frames + summary_frames) * 100)
                    self.progress.emit(progress_pct, fps)
            
            out.release()
            clip.close()
            clear_gradient_cache()
            
            if not self.stopped:
                self.finished.emit(output_file)
            
        except Exception as e:
            import traceback
            err_msg = f"{str(e)}\n{traceback.format_exc()}"
            print(f"[RENDER ERROR] {err_msg}", flush=True)
            self.error.emit(str(e))
    
    def pause(self):
        self.paused = True
    
    def resume(self):
        self.paused = False
    
    def stop(self):
        self.stopped = True

class VeloMetricsGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.render_thread = None
        self.current_lang = "EN"
        self.video_label = None
        self.gpx_label = None
        self.output_label = None
        self.age_label = None
        self.weight_label = None
        self.bike_label = None
        self.offset_label = None
        self.theme_label = None
        self.demo_duration_label = None
        self.start_time_label = None
        self.end_time_label = None
        self.video_btn = None
        self.gpx_btn = None
        self.output_btn = None
        self.settings_file = Path.home() / '.velometrics_settings.json'
        self.initUI()
        self.load_settings()
        
    def initUI(self):
        self.setWindowTitle(self.tr("window_title"))
        self.setGeometry(100, 100, 1200, 870)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel - Settings with scroll
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        left_panel = QWidget()
        layout = QVBoxLayout(left_panel)
        
        scroll_area.setWidget(left_panel)
        
        # Right panel - Preview + Controls
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Language Group
        lang_group = QGroupBox("🌐 " + self.tr("language"))
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel(self.tr("language")))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(['EN', 'TR'])
        self.lang_combo.setCurrentText(self.current_lang)
        self.lang_combo.currentTextChanged.connect(self.change_language)
        lang_layout.addWidget(self.lang_combo)
        lang_group.setLayout(lang_layout)
        right_layout.addWidget(lang_group)
        
        # Units Group
        units_group = QGroupBox("📏 " + self.tr("units"))
        units_layout = QHBoxLayout()
        units_layout.addWidget(QLabel(self.tr("units")))
        self.units_combo = QComboBox()
        self.units_combo.addItems(['Metric', 'Imperial'])
        self.units_combo.setCurrentText('Metric')
        self.units_combo.currentTextChanged.connect(self.change_units)
        self.units_combo.currentTextChanged.connect(self.update_preview)
        units_layout.addWidget(self.units_combo)
        units_group.setLayout(units_layout)
        right_layout.addWidget(units_group)
        
        # Preview
        preview_group = QGroupBox("🖼️ " + self.tr("preview"))
        preview_layout = QVBoxLayout()
        self.preview_label = QLabel("Tema ve widget seçimi yapın")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumSize(600, 400)
        self.preview_label.setStyleSheet("border: 2px solid #ccc; background: #000;")
        
        # Initial preview
        QTimer.singleShot(500, self.update_preview)
        preview_layout.addWidget(self.preview_label)
        preview_group.setLayout(preview_layout)
        right_layout.addWidget(preview_group)
        
        # Control Buttons
        control_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶ " + self.tr("start"))
        self.start_btn.clicked.connect(self.start_render)
        self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        control_layout.addWidget(self.start_btn)
        
        self.pause_btn = QPushButton("⏸ " + self.tr("pause"))
        self.pause_btn.clicked.connect(self.pause_render)
        self.pause_btn.setEnabled(False)
        control_layout.addWidget(self.pause_btn)
        
        self.stop_btn = QPushButton("⏹ " + self.tr("stop"))
        self.stop_btn.clicked.connect(self.stop_render)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("background-color: #f44336; color: white; font-weight: bold; padding: 10px;")
        control_layout.addWidget(self.stop_btn)
        
        right_layout.addLayout(control_layout)
        
        # Progress
        progress_group = QGroupBox("📊 " + self.tr("progress"))
        progress_layout = QVBoxLayout()
        
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel(self.tr("ready"))
        self.status_label.setAlignment(Qt.AlignCenter)
        progress_layout.addWidget(self.status_label)
        
        progress_group.setLayout(progress_layout)
        right_layout.addWidget(progress_group)
        right_layout.addStretch()
        
        scroll_area.setMinimumWidth(630)
        main_layout.addWidget(scroll_area, 2)
        main_layout.addWidget(right_panel, 1)
        
        # Files Group
        files_group = QGroupBox("📁 " + self.tr("files"))
        files_layout = QGridLayout()
        
        self.video_label = QLabel(self.tr("video"))
        files_layout.addWidget(self.video_label, 0, 0)
        self.video_input = QLineEdit()
        files_layout.addWidget(self.video_input, 0, 1)
        self.video_btn = QPushButton(self.tr("select"))
        self.video_btn.clicked.connect(self.select_video)
        files_layout.addWidget(self.video_btn, 0, 2)
        
        self.gpx_label = QLabel(self.tr("gpx"))
        files_layout.addWidget(self.gpx_label, 1, 0)
        self.gpx_input = QLineEdit()
        files_layout.addWidget(self.gpx_input, 1, 1)
        self.gpx_btn = QPushButton(self.tr("select"))
        self.gpx_btn.clicked.connect(self.select_gpx)
        files_layout.addWidget(self.gpx_btn, 1, 2)
        
        self.output_label = QLabel(self.tr("output"))
        files_layout.addWidget(self.output_label, 2, 0)
        self.output_input = QLineEdit()
        self.output_input.setPlaceholderText(self.tr("output_placeholder"))
        files_layout.addWidget(self.output_input, 2, 1)
        self.output_btn = QPushButton(self.tr("select"))
        self.output_btn.clicked.connect(self.select_output)
        files_layout.addWidget(self.output_btn, 2, 2)
        
        files_group.setLayout(files_layout)
        layout.addWidget(files_group)
        
        # User Settings Group
        user_group = QGroupBox("👤 " + self.tr("user_settings"))
        user_layout = QGridLayout()
        
        self.age_label = QLabel(self.tr("age"))
        user_layout.addWidget(self.age_label, 0, 0)
        self.age_spin = QSpinBox()
        self.age_spin.setRange(10, 100)
        self.age_spin.setValue(35)
        user_layout.addWidget(self.age_spin, 0, 1)
        
        self.weight_label = QLabel(self.tr("weight_kg"))
        user_layout.addWidget(self.weight_label, 1, 0)
        self.weight_spin = QDoubleSpinBox()
        self.weight_spin.setRange(30, 200)
        self.weight_spin.setValue(75)
        user_layout.addWidget(self.weight_spin, 1, 1)
        
        self.bike_label = QLabel(self.tr("bike_kg"))
        user_layout.addWidget(self.bike_label, 2, 0)
        self.bike_spin = QDoubleSpinBox()
        self.bike_spin.setRange(5, 30)
        self.bike_spin.setValue(10)
        user_layout.addWidget(self.bike_spin, 2, 1)
        
        self.offset_label = QLabel(self.tr("time_offset"))
        user_layout.addWidget(self.offset_label, 3, 0)
        offset_layout = QHBoxLayout()
        self.offset_min_spin = QSpinBox()
        self.offset_min_spin.setRange(-60, 60)
        self.offset_min_spin.setValue(0)
        self.offset_min_spin.setSuffix(" " + self.tr("min"))
        offset_layout.addWidget(self.offset_min_spin)
        self.offset_sec_spin = QSpinBox()
        self.offset_sec_spin.setRange(-59, 59)
        self.offset_sec_spin.setValue(0)
        self.offset_sec_spin.setSuffix(" " + self.tr("sec"))
        offset_layout.addWidget(self.offset_sec_spin)
        user_layout.addLayout(offset_layout, 3, 1)
        
        # Calculate sync button
        self.auto_sync_btn = QPushButton("🔄 Calculate Time Offset")
        self.auto_sync_btn.clicked.connect(self.calculate_auto_sync)
        user_layout.addWidget(self.auto_sync_btn, 4, 0, 1, 2)
        
        self.ftp_label = QLabel(self.tr("ftp"))
        user_layout.addWidget(self.ftp_label, 5, 0)
        self.ftp_spin = QSpinBox()
        self.ftp_spin.setRange(0, 500)
        self.ftp_spin.setValue(0)
        self.ftp_spin.setSpecialValueText(self.tr("select_files") if self.current_lang == 'TR' else "None")
        self.ftp_spin.setSuffix(" W")
        user_layout.addWidget(self.ftp_spin, 5, 1)
        
        self.gender_label = QLabel(self.tr("gender"))
        user_layout.addWidget(self.gender_label, 6, 0)
        self.gender_combo = QComboBox()
        self.gender_combo.addItems([self.tr("male"), self.tr("female")])
        user_layout.addWidget(self.gender_combo, 6, 1)
        
        user_group.setLayout(user_layout)
        layout.addWidget(user_group)
        
        # Theme Group
        theme_group = QGroupBox("🎨 " + self.tr("theme"))
        theme_layout = QHBoxLayout()
        
        self.theme_label = QLabel(self.tr("theme_label"))
        theme_layout.addWidget(self.theme_label)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(['classic', 'minimal', 'neon', 'retro', 'sport', 'performance'])
        self.theme_combo.currentTextChanged.connect(self.update_preview)
        theme_layout.addWidget(self.theme_combo)
        
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
      
        # Widgets Group
        widgets_group = QGroupBox("🎛️ " + self.tr("widgets"))
        widgets_layout = QGridLayout()
        
        self.widget_checks = {}
        widgets = [
            ('altitude', self.tr('altitude')),
            ('distance', self.tr('distance')),
            ('heart_rate', self.tr('heart_rate')),
            ('temperature', 'Temp'),
            ('speed', self.tr('speed')),
            ('gradient', self.tr('gradient')),
            ('cadence', self.tr('cadence')),
            ('power', self.tr('power')),
            ('date_time', 'Date/Time'),
            ('elevation_profile', self.tr('elevation_profile')),
            ('route_map', self.tr('route_map')),
            ('progress_bar', self.tr('progress_bar'))
        ]
        
        for i, (key, label) in enumerate(widgets):
            check = QCheckBox(label)
            check.setChecked(True)
            check.stateChanged.connect(self.update_preview)
            self.widget_checks[key] = check
            widgets_layout.addWidget(check, i // 2, i % 2)
        
        widgets_group.setLayout(widgets_layout)
        layout.addWidget(widgets_group)
        
        # Render Settings Group
        render_group = QGroupBox("⚙️ " + self.tr("render_settings"))
        render_layout = QGridLayout()
        
        self.demo_check = QCheckBox(self.tr("demo_mode"))
        self.demo_check.setChecked(True)
        self.demo_check.stateChanged.connect(self.toggle_demo_mode)
        render_layout.addWidget(self.demo_check, 0, 0, 1, 2)
        
        self.summary_check = QCheckBox(self.tr("summary"))
        self.summary_check.setChecked(True)
        render_layout.addWidget(self.summary_check, 1, 0, 1, 2)
        
        self.demo_duration_label = QLabel(self.tr("demo_duration"))
        render_layout.addWidget(self.demo_duration_label, 2, 0)
        self.demo_duration_spin = QSpinBox()
        self.demo_duration_spin.setRange(5, 300)
        self.demo_duration_spin.setValue(30)
        render_layout.addWidget(self.demo_duration_spin, 2, 1)
        
        self.start_time_label = QLabel(self.tr("start_time"))
        render_layout.addWidget(self.start_time_label, 3, 0)
        start_layout = QHBoxLayout()
        self.start_min_spin = QSpinBox()
        self.start_min_spin.setRange(0, 999)
        self.start_min_spin.setValue(0)
        self.start_min_spin.setSuffix(" dk")
        start_layout.addWidget(self.start_min_spin)
        self.start_sec_spin = QSpinBox()
        self.start_sec_spin.setRange(0, 59)
        self.start_sec_spin.setValue(0)
        self.start_sec_spin.setSuffix(" sn")
        start_layout.addWidget(self.start_sec_spin)
        render_layout.addLayout(start_layout, 3, 1)
        
        self.end_time_label = QLabel(self.tr("end_time"))
        render_layout.addWidget(self.end_time_label, 4, 0)
        end_layout = QHBoxLayout()
        self.end_min_spin = QSpinBox()
        self.end_min_spin.setRange(0, 999)
        self.end_min_spin.setValue(0)
        self.end_min_spin.setSuffix(" dk")
        self.end_min_spin.setEnabled(False)
        end_layout.addWidget(self.end_min_spin)
        self.end_sec_spin = QSpinBox()
        self.end_sec_spin.setRange(0, 59)
        self.end_sec_spin.setValue(0)
        self.end_sec_spin.setSuffix(" sn")
        self.end_sec_spin.setEnabled(False)
        end_layout.addWidget(self.end_sec_spin)
        render_layout.addLayout(end_layout, 4, 1)
        
        render_group.setLayout(render_layout)
        layout.addWidget(render_group)
        layout.addStretch()
        
    def select_video(self):
        file, _ = QFileDialog.getOpenFileName(self, "Video Seç", "", "Video Files (*.mp4 *.mov *.avi)")
        if file:
            self.video_input.setText(file)
            self.save_settings()
    
    def select_gpx(self):
        file, _ = QFileDialog.getOpenFileName(self, "GPX Seç", "", "GPX Files (*.gpx)")
        if file:
            self.gpx_input.setText(file)
            self.save_settings()
    

    
    def calculate_auto_sync(self):
        """Video ve GPX metadata'sından otomatik offset hesapla"""
        video_file = self.video_input.text()
        gpx_file = self.gpx_input.text()
        
        if not video_file or not gpx_file:
            self.status_label.setText("❌ " + self.tr("select_files"))
            return
        
        if not os.path.exists(video_file):
            self.status_label.setText("❌ " + self.tr("video_not_found", file=video_file))
            return
        
        if not os.path.exists(gpx_file):
            self.status_label.setText("❌ " + self.tr("gpx_not_found", file=gpx_file))
            return
        
        try:
            from time_sync import calculate_auto_offset
            from data_handler import parse_gpx
            
            self.status_label.setText("🔄 " + self.tr("calculating_sync"))
            QApplication.processEvents()
            
            # GPX parse et
            print("[AUTO_SYNC] Parsing GPX...")
            gpx_points = parse_gpx(gpx_file)
            if not gpx_points:
                self.status_label.setText("❌ " + self.tr("sync_error", error="GPX file could not be read"))
                return
            
            # Otomatik offset hesapla
            print("[AUTO_SYNC] Calculating offset...")
            auto_offset = calculate_auto_offset(video_file, gpx_points)
            
            if auto_offset is None:
                self.status_label.setText("❌ " + self.tr("sync_failed"))
                return
            
            # Offset'i spinbox'lara yaz
            offset_min = int(auto_offset // 60)
            offset_sec = int(auto_offset % 60)
            
            print(f"[AUTO_SYNC] Setting offset: {offset_min}m {offset_sec}s (total: {auto_offset}s)")
            self.offset_min_spin.setValue(offset_min)
            self.offset_sec_spin.setValue(offset_sec)
            
            if auto_offset > 0:
                msg = "✅ " + self.tr("sync_success_after", seconds=abs(auto_offset), minutes=abs(auto_offset)/60)
            elif auto_offset < 0:
                msg = "✅ " + self.tr("sync_success_before", seconds=abs(auto_offset), minutes=abs(auto_offset)/60)
            else:
                msg = "✅ " + self.tr("sync_success_same")
            
            self.status_label.setText(msg)
            
        except Exception as e:
            import traceback
            self.status_label.setText("❌ " + self.tr("sync_error", error=str(e)))
            print(f"[AUTO_SYNC ERROR] {e}")
            print(traceback.format_exc())
    
    def select_output(self):
        file, _ = QFileDialog.getSaveFileName(self, "Çıktı Dosyası", "", "Video Files (*.mp4)")
        if file:
            if not file.endswith('.mp4'):
                file += '.mp4'
            self.output_input.setText(file)
            self.save_settings()
    
    def toggle_demo_mode(self):
        is_demo = self.demo_check.isChecked()
        self.demo_duration_spin.setEnabled(is_demo)
        self.end_min_spin.setEnabled(not is_demo)
        self.end_sec_spin.setEnabled(not is_demo)
    
    def update_preview(self):
        try:
            import cv2
            import numpy as np
            import os
            from themes import get_theme
            from utils import draw_concave_rect_fast, draw_speed_icon, draw_heart_icon, draw_mountain_icon, draw_cadence_icon, draw_power_icon, draw_gradient_icon, draw_route_icon, draw_elevation_icon, draw_cyclist_arrow
            import config
            
            bg_paths = ['onizleme.png', 'usr/share/onizleme.png', '../onizleme.png']
            bg = None
            for bg_path in bg_paths:
                if os.path.exists(bg_path):
                    bg = cv2.imread(bg_path)
                    if bg is not None:
                        break
            
            if bg is None:
                bg = np.zeros((400, 600, 3), dtype=np.uint8)
            else:
                bg = cv2.resize(bg, (600, 400))
            
            theme_name = self.theme_combo.currentText()
            theme = get_theme(theme_name)
            config.COLORS = theme['colors']
            config.OPACITY = theme['opacity']
            config.PANEL_BG_ENABLED = theme['panel_bg_enabled']
            
            color = config.COLORS.get('text', (255, 255, 255))
            primary = config.COLORS.get('primary', (100, 200, 255))
            
            w_width = 140
            w_height = 50
            padding = 15
            gap = 10
            
            # LEFT COLUMN (altitude, distance, gradient, temperature)
            x_left = padding
            y_top = padding + 40
            y_pos = y_top
            
            is_imperial = self.units_combo.currentText() == 'Imperial'
            
            if self.widget_checks.get('altitude', None) and self.widget_checks['altitude'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_left, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                draw_mountain_icon(bg, x_left + 20, y_pos + 25, 12, color)
                alt_val = "2789" if is_imperial else "850"
                alt_unit = "ft" if is_imperial else "m"
                cv2.putText(bg, alt_val, (x_left + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.putText(bg, alt_unit, (x_left + 95, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                y_pos += w_height + gap
            
            if self.widget_checks.get('distance', None) and self.widget_checks['distance'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_left, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                draw_route_icon(bg, x_left + 20, y_pos + 25, 12, color)
                dist_val = "7.8" if is_imperial else "12.5"
                dist_unit = "mi" if is_imperial else "km"
                cv2.putText(bg, dist_val, (x_left + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.putText(bg, dist_unit, (x_left + 95, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                y_pos += w_height + gap
            
            if self.widget_checks.get('gradient', None) and self.widget_checks['gradient'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_left, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                draw_gradient_icon(bg, x_left + 20, y_pos + 25, 12, color, 5.5)
                cv2.putText(bg, "5.5", (x_left + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.putText(bg, "%", (x_left + 95, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                y_pos += w_height + gap
            
            if self.widget_checks.get('temperature', None) and self.widget_checks['temperature'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_left, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                from utils import draw_temperature_icon
                temp_color = config.COLORS.get('temperature', config.COLORS.get('accent', (0, 255, 255)))
                draw_temperature_icon(bg, x_left + 20, y_pos + 25, 12, temp_color)
                temp_val = "64" if is_imperial else "18"
                temp_unit = "F" if is_imperial else "C"
                cv2.putText(bg, temp_val, (x_left + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.circle(bg, (x_left + 83, y_pos + 22), 2, color, 1, cv2.LINE_AA)
                cv2.putText(bg, temp_unit, (x_left + 90, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            
            # RIGHT COLUMN (speed, heart_rate, power, cadence)
            x_right = 600 - padding - w_width
            y_pos = y_top
            
            if self.widget_checks.get('speed', None) and self.widget_checks['speed'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_right, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                speed_val_num = 22.1 if is_imperial else 35.5
                draw_speed_icon(bg, x_right + 20, y_pos + 25, 12, color, speed_val_num)
                speed_val = "22.1" if is_imperial else "35.5"
                speed_unit = "mph" if is_imperial else "km/h"
                cv2.putText(bg, speed_val, (x_right + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.putText(bg, speed_unit, (x_right + 85, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                y_pos += w_height + gap
            
            if self.widget_checks.get('heart_rate', None) and self.widget_checks['heart_rate'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_right, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                zone_color = config.COLORS.get('zone3', (255, 150, 0))
                draw_heart_icon(bg, x_right + 20, y_pos + 25, 12, zone_color, True)
                cv2.putText(bg, "145", (x_right + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.putText(bg, "bpm", (x_right + 85, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                cv2.putText(bg, "Z3", (x_right + 115, y_pos + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.35, zone_color, 1)
                y_pos += w_height + gap
            
            if self.widget_checks.get('power', None) and self.widget_checks['power'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_right, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                power_color = config.COLORS.get('accent', (0, 255, 255))
                draw_power_icon(bg, x_right + 20, y_pos + 25, 12, power_color, 250)
                cv2.putText(bg, "250", (x_right + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.putText(bg, "W", (x_right + 95, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                y_pos += w_height + gap
            
            if self.widget_checks.get('cadence', None) and self.widget_checks['cadence'].isChecked():
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, x_right, y_pos, w_width, w_height, 8, config.OPACITY.get('panel', 0.7))
                draw_cadence_icon(bg, x_right + 20, y_pos + 25, 12, color)
                cv2.putText(bg, "90", (x_right + 45, y_pos + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
                cv2.putText(bg, "rpm", (x_right + 85, y_pos + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            
            # BOTTOM WIDGETS
            bottom_y = 400 - padding - 80
            
            if self.widget_checks.get('elevation_profile', None) and self.widget_checks['elevation_profile'].isChecked():
                box_w = 180
                box_h = 70
                box_x = padding
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, box_x, bottom_y, box_w, box_h, 8, config.OPACITY.get('panel', 0.7))
                cv2.putText(bg, "Elevation", (box_x + 10, bottom_y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.35, color, 1)
                pts = np.array([[box_x+10, bottom_y+50], [box_x+40, bottom_y+35], [box_x+70, bottom_y+45], 
                               [box_x+100, bottom_y+30], [box_x+130, bottom_y+40], [box_x+170, bottom_y+35]], np.int32)
                cv2.polylines(bg, [pts], False, primary, 2)
            
            if self.widget_checks.get('route_map', None) and self.widget_checks['route_map'].isChecked():
                box_w = 180
                box_h = 70
                box_x = 600 - padding - box_w
                if config.PANEL_BG_ENABLED:
                    draw_concave_rect_fast(bg, box_x, bottom_y, box_w, box_h, 8, config.OPACITY.get('panel', 0.7))
                cv2.putText(bg, "Map", (box_x + 10, bottom_y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.35, color, 1)
                route_pts = np.array([[box_x+30, bottom_y+55], [box_x+50, bottom_y+45], [box_x+70, bottom_y+40], [box_x+90, bottom_y+35], [box_x+110, bottom_y+30], [box_x+130, bottom_y+28], [box_x+150, bottom_y+25]], np.int32)
                cv2.polylines(bg, [route_pts], False, (100, 100, 100), 3)
                past_pts = np.array([[box_x+30, bottom_y+55], [box_x+50, bottom_y+45], [box_x+70, bottom_y+40], [box_x+90, bottom_y+35]], np.int32)
                cv2.polylines(bg, [past_pts], False, (0, 255, 0), 3)
                draw_cyclist_arrow(bg, box_x+90, bottom_y+35, 45, 15, (0, 255, 255))
            
            if self.widget_checks.get('progress_bar', None) and self.widget_checks['progress_bar'].isChecked():
                bar_w = 200
                bar_h = 6
                bar_x = (600 - bar_w) // 2
                bar_y = 400 - padding - 10
                cv2.rectangle(bg, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (80, 80, 80), -1)
                cv2.rectangle(bg, (bar_x, bar_y), (bar_x + int(bar_w * 0.45), bar_y + bar_h), primary, -1)
            
            cv2.putText(bg, f"Theme: {theme_name}", (padding, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            rgb = cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb.shape
            bytes_per_line = ch * w
            qt_image = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_image)
            
            self.preview_label.setPixmap(pixmap)
            self.preview_label.setScaledContents(True)
        except Exception as e:
            self.preview_label.setText(f"Önizleme hatası: {str(e)}")
            self.preview_label.setStyleSheet("color: red; padding: 20px;")
    
    
    def change_language(self, lang):
        try:
            self.current_lang = lang
            self.update_ui_texts()
            self.update_preview()
        except Exception as e:
            print(f"Error changing language: {e}")
    
    def tr(self, key, **kwargs):
        return get_text(key, self.current_lang, **kwargs)
    
    
    def change_units(self, unit_system):
        if unit_system == 'Imperial':
            current_weight = self.weight_spin.value()
            current_bike = self.bike_spin.value()
            self.weight_spin.setValue(current_weight * 2.20462)
            self.bike_spin.setValue(current_bike * 2.20462)
            if self.weight_label:
                self.weight_label.setText(self.tr('weight_lb'))
            if self.bike_label:
                self.bike_label.setText(self.tr('bike_lb'))
        else:
            current_weight = self.weight_spin.value()
            current_bike = self.bike_spin.value()
            self.weight_spin.setValue(current_weight / 2.20462)
            self.bike_spin.setValue(current_bike / 2.20462)
            if self.weight_label:
                self.weight_label.setText(self.tr('weight_kg'))
            if self.bike_label:
                self.bike_label.setText(self.tr('bike_kg'))

    
    def update_ui_texts(self):
        try:
            self.setWindowTitle(self.tr('window_title'))
            
            # Update file labels
            if hasattr(self, 'video_label') and self.video_label:
                self.video_label.setText(self.tr('video'))
            if hasattr(self, 'gpx_label') and self.gpx_label:
                self.gpx_label.setText(self.tr('gpx'))
            if hasattr(self, 'output_label') and self.output_label:
                self.output_label.setText(self.tr('output'))
            if hasattr(self, 'video_btn') and self.video_btn:
                self.video_btn.setText(self.tr('select'))
            if hasattr(self, 'gpx_btn') and self.gpx_btn:
                self.gpx_btn.setText(self.tr('select'))
            if hasattr(self, 'output_btn') and self.output_btn:
                self.output_btn.setText(self.tr('select'))
            
            # Update user settings labels
            if hasattr(self, 'age_label') and self.age_label:
                self.age_label.setText(self.tr('age'))
            if hasattr(self, 'weight_label') and self.weight_label:
                unit_system = self.units_combo.currentText()
                if unit_system == 'Imperial':
                    self.weight_label.setText(self.tr('weight_lb'))
                else:
                    self.weight_label.setText(self.tr('weight_kg'))
            if hasattr(self, 'bike_label') and self.bike_label:
                unit_system = self.units_combo.currentText()
                if unit_system == 'Imperial':
                    self.bike_label.setText(self.tr('bike_lb'))
                else:
                    self.bike_label.setText(self.tr('bike_kg'))
            if hasattr(self, 'offset_label') and self.offset_label:
                self.offset_label.setText(self.tr('time_offset'))
            if hasattr(self, 'ftp_label') and self.ftp_label:
                self.ftp_label.setText(self.tr('ftp'))
            if hasattr(self, 'gender_label') and self.gender_label:
                self.gender_label.setText(self.tr('gender'))
            if hasattr(self, 'gender_combo') and self.gender_combo:
                current = self.gender_combo.currentIndex()
                self.gender_combo.clear()
                self.gender_combo.addItems([self.tr('male'), self.tr('female')])
                self.gender_combo.setCurrentIndex(current)
            
            # Update theme label
            if hasattr(self, 'theme_label') and self.theme_label:
                self.theme_label.setText(self.tr('theme_label'))
            
            # Update render settings
            if hasattr(self, 'demo_duration_label') and self.demo_duration_label:
                self.demo_duration_label.setText(self.tr('demo_duration'))
            if hasattr(self, 'start_time_label') and self.start_time_label:
                self.start_time_label.setText(self.tr('start_time'))
            if hasattr(self, 'end_time_label') and self.end_time_label:
                self.end_time_label.setText(self.tr('end_time'))
            
            # Update buttons
            if hasattr(self, 'start_btn') and self.start_btn:
                self.start_btn.setText('▶ ' + self.tr('start'))
            if hasattr(self, 'pause_btn') and self.pause_btn:
                self.pause_btn.setText('⏸ ' + self.tr('pause'))
            if hasattr(self, 'stop_btn') and self.stop_btn:
                self.stop_btn.setText('⏹ ' + self.tr('stop'))
            if hasattr(self, 'demo_check') and self.demo_check:
                self.demo_check.setText(self.tr('demo_mode'))
            if hasattr(self, 'summary_check') and self.summary_check:
                self.summary_check.setText(self.tr('summary'))
            
            # Update spinbox suffixes
            if hasattr(self, 'offset_min_spin') and self.offset_min_spin:
                self.offset_min_spin.setSuffix(" " + self.tr("min"))
            if hasattr(self, 'offset_sec_spin') and self.offset_sec_spin:
                self.offset_sec_spin.setSuffix(" " + self.tr("sec"))
            if hasattr(self, 'start_min_spin') and self.start_min_spin:
                self.start_min_spin.setSuffix(" " + self.tr("min"))
            if hasattr(self, 'start_sec_spin') and self.start_sec_spin:
                self.start_sec_spin.setSuffix(" " + self.tr("sec"))
            if hasattr(self, 'end_min_spin') and self.end_min_spin:
                self.end_min_spin.setSuffix(" " + self.tr("min"))
            if hasattr(self, 'end_sec_spin') and self.end_sec_spin:
                self.end_sec_spin.setSuffix(" " + self.tr("sec"))
            
            # Update status
            if hasattr(self, 'status_label') and self.status_label:
                if 'Ready' in self.status_label.text() or 'Hazır' in self.status_label.text():
                    self.status_label.setText(self.tr('ready'))
        except Exception as e:
            print(f"Error updating UI texts: {e}")


    def start_render(self):
        if not self.video_input.text() or not self.gpx_input.text():
            self.status_label.setText("❌ " + self.tr("select_files"))
            return
        
        # Calculate time offset
        time_offset = (self.offset_min_spin.value() * 60) + self.offset_sec_spin.value()
        
        # Calculate start and end times
        start_time = (self.start_min_spin.value() * 60) + self.start_sec_spin.value()
        end_time = (self.end_min_spin.value() * 60) + self.end_sec_spin.value()
        
        # Output file
        output_file = self.output_input.text()
        if not output_file:
            output_file = f"vlog_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        
        settings = {
            'video_file': self.video_input.text(),
            'gpx_file': self.gpx_input.text(),
            'theme': self.theme_combo.currentText(),
            'time_offset': time_offset,
            'user_age': self.age_spin.value(),
            'rider_weight': self.weight_spin.value() / 2.20462 if self.units_combo.currentText() == 'Imperial' else self.weight_spin.value(),
            'bike_weight': self.bike_spin.value() / 2.20462 if self.units_combo.currentText() == 'Imperial' else self.bike_spin.value(),
            'ftp': self.ftp_spin.value() if self.ftp_spin.value() > 0 else None,
            'gender': 'male' if 'Male' in self.gender_combo.currentText() else 'female',
            'show_summary': self.summary_check.isChecked(),
            'demo_mode': self.demo_check.isChecked(),
            'demo_duration': self.demo_duration_spin.value(),
            'start_time': start_time,
            'end_time': end_time if end_time > 0 else 999999,
            'output_file': output_file,
            'widgets': {k: v.isChecked() for k, v in self.widget_checks.items()}
        }
        
        self.render_thread = RenderThread(settings)
        self.render_thread.progress.connect(self.update_progress)
        self.render_thread.finished.connect(self.render_finished)
        self.render_thread.error.connect(self.render_error)
        self.render_thread.start()
        
        self.start_btn.setEnabled(False)
        self.pause_btn.setEnabled(True)
        self.stop_btn.setEnabled(True)
        self.status_label.setText("⚙️ " + self.tr("rendering").format(percent=0, fps=0))
    
    def pause_render(self):
        if self.render_thread:
            if self.render_thread.paused:
                self.render_thread.resume()
                self.pause_btn.setText("⏸ " + self.tr("pause"))
                self.status_label.setText("⚙️ " + self.tr("rendering").format(percent=0, fps=0))
            else:
                self.render_thread.pause()
                self.pause_btn.setText("▶ " + self.tr("resume"))
                self.status_label.setText("⏸ " + self.tr("paused"))
    
    def stop_render(self):
        if self.render_thread:
            self.render_thread.stop()
            self.status_label.setText("⏹ " + self.tr("stopped"))
            self.reset_buttons()
    
    def update_progress(self, percent, fps):
        self.progress_bar.setValue(percent)
        self.status_label.setText("⚙️ " + self.tr("rendering").format(percent=percent, fps=fps))
    
    def render_finished(self, output_file):
        self.status_label.setText("✅ " + self.tr("completed").format(file=output_file))
        self.progress_bar.setValue(100)
        self.reset_buttons()
    
    def render_error(self, error_msg):
        self.status_label.setText("❌ " + self.tr("error").format(msg=error_msg))
        self.reset_buttons()
    
    def reset_buttons(self):
        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.pause_btn.setText("⏸ " + self.tr("pause"))
        self.stop_btn.setEnabled(False)
    
    def save_settings(self):
        """Save last used files to settings file"""
        try:
            settings = {
                'video_file': self.video_input.text(),
                'gpx_file': self.gpx_input.text(),
                'output_file': self.output_input.text(),
            }
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f)
        except Exception as e:
            print(f"Failed to save settings: {e}")
    
    def load_settings(self):
        """Load last used files from settings file"""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    self.video_input.setText(settings.get('video_file', ''))
                    self.gpx_input.setText(settings.get('gpx_file', ''))
                    self.output_input.setText(settings.get('output_file', ''))
        except Exception as e:
            print(f"Failed to load settings: {e}")

if __name__ == '__main__':
    if not MODULES_AVAILABLE:
        print(f"❌ HATA: Gerekli modüller yüklenemedi!")
        print(f"Detay: {IMPORT_ERROR}")
        sys.exit(1)
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    gui = VeloMetricsGUI()
    gui.show()
    sys.exit(app.exec_())
