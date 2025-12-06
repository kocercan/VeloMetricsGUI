#!/usr/bin/env python3
import sys
import os

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QLineEdit, 
                             QComboBox, QCheckBox, QProgressBar, QFileDialog,
                             QGroupBox, QSpinBox, QDoubleSpinBox, QGridLayout)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QFont
from datetime import datetime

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
        
    def run(self):
        try:
            if not MODULES_AVAILABLE:
                self.error.emit(f"Module import error: {IMPORT_ERROR}")
                return
            
            # Update config
            config.GPX_DOSYASI = self.settings['gpx_file']
            config.VIDEO_DOSYASI = self.settings['video_file']
            config.SELECTED_THEME = self.settings['theme']
            config.ZAMAN_OFFSET_SANIYE = self.settings['time_offset']
            config.USER_AGE = self.settings['user_age']
            config.RIDER_WEIGHT_KG = self.settings['rider_weight']
            config.BIKE_WEIGHT_KG = self.settings['bike_weight']
            config.DEMO_MODU = self.settings['demo_mode']
            config.WIDGETS_ENABLED = self.settings['widgets']
            
            # Reload theme
            from themes import get_theme
            current_theme = get_theme(config.SELECTED_THEME)
            config.COLORS = current_theme['colors']
            config.OPACITY = current_theme['opacity']
            config.PANEL_BG_ENABLED = current_theme['panel_bg_enabled']
            
            # Load video and GPX
            clip = VideoFileClip(config.VIDEO_DOSYASI)
            data_handler = DataHandler(config.GPX_DOSYASI)
            
            W, H = int(clip.size[0]), int(clip.size[1])
            fps = clip.fps
            duration = clip.duration if not config.DEMO_MODU else min(30, clip.duration)
            
            # Output file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"vlog_{timestamp}.mp4"
            
            # Create VideoWriter
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_file, fourcc, fps, (W, H))
            
            total_frames = int(duration * fps)
            hud_cache = {'t': -9999.0, 'bgr': None, 'alpha': None}
            
            for frame_idx in range(total_frames):
                if self.stopped:
                    break
                    
                while self.paused and not self.stopped:
                    self.msleep(100)
                
                t_sec = frame_idx / fps
                frame_rgb = clip.get_frame(t_sec)
                img_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
                
                data = data_handler.get_data(t_sec)
                hud_bgr, hud_alpha = render_unified_hud(img_bgr, data, data_handler, t_sec)
                
                if hud_alpha is not None and hud_bgr is not None:
                    a3 = np.dstack([hud_alpha, hud_alpha, hud_alpha])
                    composed = (img_bgr.astype(np.float32) * (1.0 - a3) + 
                               hud_bgr.astype(np.float32) * a3)
                    composed = np.clip(composed, 0, 255).astype(np.uint8)
                else:
                    composed = img_bgr
                
                out.write(composed)
                
                progress_pct = int((frame_idx + 1) / total_frames * 100)
                render_fps = fps if frame_idx == 0 else (frame_idx + 1) / t_sec
                self.progress.emit(progress_pct, render_fps)
            
            out.release()
            clip.close()
            clear_gradient_cache()
            
            if not self.stopped:
                self.finished.emit(output_file)
            
        except Exception as e:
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
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('VeloMetrics - Video Renderer')
        self.setGeometry(100, 100, 800, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Files Group
        files_group = QGroupBox("📁 Dosyalar / Files")
        files_layout = QGridLayout()
        
        files_layout.addWidget(QLabel("Video:"), 0, 0)
        self.video_input = QLineEdit()
        files_layout.addWidget(self.video_input, 0, 1)
        video_btn = QPushButton("Seç")
        video_btn.clicked.connect(self.select_video)
        files_layout.addWidget(video_btn, 0, 2)
        
        files_layout.addWidget(QLabel("GPX:"), 1, 0)
        self.gpx_input = QLineEdit()
        files_layout.addWidget(self.gpx_input, 1, 1)
        gpx_btn = QPushButton("Seç")
        gpx_btn.clicked.connect(self.select_gpx)
        files_layout.addWidget(gpx_btn, 1, 2)
        
        files_group.setLayout(files_layout)
        layout.addWidget(files_group)
        
        # User Settings Group
        user_group = QGroupBox("👤 Kullanıcı Ayarları / User Settings")
        user_layout = QGridLayout()
        
        user_layout.addWidget(QLabel("Yaş / Age:"), 0, 0)
        self.age_spin = QSpinBox()
        self.age_spin.setRange(10, 100)
        self.age_spin.setValue(35)
        user_layout.addWidget(self.age_spin, 0, 1)
        
        user_layout.addWidget(QLabel("Ağırlık / Weight (kg):"), 1, 0)
        self.weight_spin = QDoubleSpinBox()
        self.weight_spin.setRange(30, 200)
        self.weight_spin.setValue(75)
        user_layout.addWidget(self.weight_spin, 1, 1)
        
        user_layout.addWidget(QLabel("Bisiklet / Bike (kg):"), 2, 0)
        self.bike_spin = QDoubleSpinBox()
        self.bike_spin.setRange(5, 30)
        self.bike_spin.setValue(10)
        user_layout.addWidget(self.bike_spin, 2, 1)
        
        user_layout.addWidget(QLabel("Zaman Offset / Time Offset (s):"), 3, 0)
        self.offset_spin = QSpinBox()
        self.offset_spin.setRange(-3600, 3600)
        self.offset_spin.setValue(0)
        user_layout.addWidget(self.offset_spin, 3, 1)
        
        user_group.setLayout(user_layout)
        layout.addWidget(user_group)
        
        # Theme Group
        theme_group = QGroupBox("🎨 Tema / Theme")
        theme_layout = QHBoxLayout()
        
        theme_layout.addWidget(QLabel("Tema:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(['classic', 'minimal', 'neon', 'retro', 'sport', 'performance'])
        theme_layout.addWidget(self.theme_combo)
        
        self.demo_check = QCheckBox("Demo Modu (30s)")
        self.demo_check.setChecked(True)
        theme_layout.addWidget(self.demo_check)
        
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
        # Widgets Group
        widgets_group = QGroupBox("🎛️ Widget'lar / Widgets")
        widgets_layout = QGridLayout()
        
        self.widget_checks = {}
        widgets = [
            ('altitude', 'Yükseklik / Altitude'),
            ('distance', 'Mesafe / Distance'),
            ('heart_rate', 'Kalp / Heart Rate'),
            ('speed', 'Hız / Speed'),
            ('gradient', 'Eğim / Gradient'),
            ('cadence', 'Kadans / Cadence'),
            ('power', 'Güç / Power'),
            ('elevation_profile', 'Eğim Grafiği / Elevation'),
            ('route_map', 'Harita / Map'),
            ('progress_bar', 'İlerleme / Progress')
        ]
        
        for i, (key, label) in enumerate(widgets):
            check = QCheckBox(label)
            check.setChecked(True)
            self.widget_checks[key] = check
            widgets_layout.addWidget(check, i // 2, i % 2)
        
        widgets_group.setLayout(widgets_layout)
        layout.addWidget(widgets_group)
        
        # Control Buttons
        control_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶ Başlat / Start")
        self.start_btn.clicked.connect(self.start_render)
        self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        control_layout.addWidget(self.start_btn)
        
        self.pause_btn = QPushButton("⏸ Duraklat / Pause")
        self.pause_btn.clicked.connect(self.pause_render)
        self.pause_btn.setEnabled(False)
        control_layout.addWidget(self.pause_btn)
        
        self.stop_btn = QPushButton("⏹ Durdur / Stop")
        self.stop_btn.clicked.connect(self.stop_render)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("background-color: #f44336; color: white; font-weight: bold; padding: 10px;")
        control_layout.addWidget(self.stop_btn)
        
        layout.addLayout(control_layout)
        
        # Progress
        progress_group = QGroupBox("📊 İlerleme / Progress")
        progress_layout = QVBoxLayout()
        
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Hazır / Ready")
        self.status_label.setAlignment(Qt.AlignCenter)
        progress_layout.addWidget(self.status_label)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
    def select_video(self):
        file, _ = QFileDialog.getOpenFileName(self, "Video Seç", "", "Video Files (*.mp4 *.mov *.avi)")
        if file:
            self.video_input.setText(file)
    
    def select_gpx(self):
        file, _ = QFileDialog.getOpenFileName(self, "GPX Seç", "", "GPX Files (*.gpx)")
        if file:
            self.gpx_input.setText(file)
    
    def start_render(self):
        if not self.video_input.text() or not self.gpx_input.text():
            self.status_label.setText("❌ Video ve GPX dosyası seçin!")
            return
        
        settings = {
            'video_file': self.video_input.text(),
            'gpx_file': self.gpx_input.text(),
            'theme': self.theme_combo.currentText(),
            'time_offset': self.offset_spin.value(),
            'user_age': self.age_spin.value(),
            'rider_weight': self.weight_spin.value(),
            'bike_weight': self.bike_spin.value(),
            'demo_mode': self.demo_check.isChecked(),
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
        self.status_label.setText("⚙️ Render başladı...")
    
    def pause_render(self):
        if self.render_thread:
            if self.render_thread.paused:
                self.render_thread.resume()
                self.pause_btn.setText("⏸ Duraklat / Pause")
                self.status_label.setText("⚙️ Render devam ediyor...")
            else:
                self.render_thread.pause()
                self.pause_btn.setText("▶ Devam / Resume")
                self.status_label.setText("⏸ Duraklatıldı...")
    
    def stop_render(self):
        if self.render_thread:
            self.render_thread.stop()
            self.status_label.setText("⏹ Durduruldu...")
            self.reset_buttons()
    
    def update_progress(self, percent, fps):
        self.progress_bar.setValue(percent)
        self.status_label.setText(f"⚙️ Render: {percent}% | Hız: {fps:.1f} fps")
    
    def render_finished(self, output_file):
        self.status_label.setText(f"✅ Tamamlandı! Dosya: {output_file}")
        self.progress_bar.setValue(100)
        self.reset_buttons()
    
    def render_error(self, error_msg):
        self.status_label.setText(f"❌ Hata: {error_msg}")
        self.reset_buttons()
    
    def reset_buttons(self):
        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.pause_btn.setText("⏸ Duraklat / Pause")
        self.stop_btn.setEnabled(False)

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
