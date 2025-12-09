# ================================================================
#  ANTRENMAN ÖZETİ MODÜLÜ (summary.py)
#  ================================================================
#  Video sonunda gösterilecek özet ekranı
#  Strava/Relive benzeri
# ================================================================

import cv2
import numpy as np
from datetime import timedelta
from config import COLORS, FONT_CONFIG, BORDER_RADIUS, OPACITY
from utils import draw_concave_rect_fast
from widgets import draw_text, _resolve_face


def calculate_calories(avg_hr, duration_minutes, weight_kg, gender='male'):
    """
    Kalori hesaplama (basitleştirilmiş formül)
    
    Args:
        avg_hr: Ortalama kalp atışı
        duration_minutes: Süre (dakika)
        weight_kg: Ağırlık (kg)
        gender: Cinsiyet ('male' veya 'female')
    
    Returns:
        float: Yakılan kalori (kcal)
    """
    if not avg_hr or avg_hr == 0:
        # HR yoksa güç/hız bazlı tahmin
        return duration_minutes * 10  # Orta tempolu bisiklet: ~10 kcal/dk
    
    # Kalp atışı bazlı kalori hesaplama
    if gender == 'male':
        calories = ((avg_hr * 0.6309) + (weight_kg * 0.1988) + (duration_minutes * 0.2017) - 55.0969) * duration_minutes / 4.184
    else:
        calories = ((avg_hr * 0.4472) + (weight_kg * 0.1263) + (duration_minutes * 0.074) - 20.4022) * duration_minutes / 4.184
    
    return max(0, calories)


def draw_summary_screen(W, H, data_handler, total_duration, rider_weight, gender='male'):
    """
    Antrenman özeti ekranı oluştur
    
    Args:
        W, H: Video boyutları
        data_handler: DataHandler instance
        total_duration: Toplam süre (saniye)
        rider_weight: Bisikletçi ağırlığı (kg)
    
    Returns:
        np.ndarray: Özet ekranı (BGR)
    """
    # Siyah arka plan
    img = np.zeros((H, W, 3), dtype=np.uint8)
    
    # İstatistikleri hesapla
    total_distance = data_handler.total_route_m / 1000  # km
    duration_str = str(timedelta(seconds=int(total_duration)))[2:7]
    
    # Yükseklik verileri
    elevations = [p['ele'] for p in data_handler.points]
    max_elevation = max(elevations)
    min_elevation = min(elevations)
    elevation_gain = sum(max(0, data_handler.points[i]['ele'] - data_handler.points[i-1]['ele']) 
                        for i in range(1, len(data_handler.points)))
    
    # Hız verileri
    speeds = []
    for i in range(1, len(data_handler.points)):
        dt = (data_handler.points[i]['t'] - data_handler.points[i-1]['t']).total_seconds()
        if dt > 0:
            dist = data_handler.points[i].get('seg_dist', 0)
            speed = (dist / dt) * 3.6  # km/h
            if 0 < speed < 100:  # Makul hızlar
                speeds.append(speed)
    
    avg_speed = sum(speeds) / len(speeds) if speeds else 0
    max_speed = max(speeds) if speeds else 0
    
    # Kalp atışı verileri
    hr_values = [p['hr'] for p in data_handler.points if p.get('hr')]
    avg_hr = sum(hr_values) / len(hr_values) if hr_values else 0
    max_hr = max(hr_values) if hr_values else 0
    
    # Kalori hesapla
    calories = calculate_calories(avg_hr, total_duration / 60, rider_weight, gender)
    
    # Başlık
    title_y = 80
    draw_text(img, "RIDE SUMMARY", (W//2 - 150, title_y), 
             FONT_CONFIG.get('font_face_title'), 1.2, COLORS['accent'], 2.5, line_type=cv2.LINE_AA)
    
    # Ana istatistikler (3 sütun)
    stats_y = 180
    col_width = W // 3
    
    # Sütun 1: Mesafe
    col1_x = col_width // 2
    draw_stat_box(img, col1_x - 120, stats_y, 240, 120, "DISTANCE", f"{total_distance:.2f}", "km")
    
    # Sütun 2: Süre
    col2_x = W // 2
    draw_stat_box(img, col2_x - 120, stats_y, 240, 120, "TIME", duration_str, "")
    
    # Sütun 3: Kalori
    col3_x = col_width * 2 + col_width // 2
    draw_stat_box(img, col3_x - 120, stats_y, 240, 120, "CALORIES", f"{int(calories)}", "kcal")
    
    # Alt istatistikler (2 satır x 3 sütun)
    stats2_y = 360
    row_height = 100
    
    # Satır 1
    draw_small_stat(img, col1_x - 100, stats2_y, "Avg Speed", f"{avg_speed:.1f} km/h")
    draw_small_stat(img, col2_x - 100, stats2_y, "Max Speed", f"{max_speed:.1f} km/h")
    draw_small_stat(img, col3_x - 100, stats2_y, "Elevation Gain", f"{int(elevation_gain)} m")
    
    # Satır 2
    stats3_y = stats2_y + row_height
    draw_small_stat(img, col1_x - 100, stats3_y, "Avg HR", f"{int(avg_hr)} bpm" if avg_hr > 0 else "-- bpm")
    draw_small_stat(img, col2_x - 100, stats3_y, "Max HR", f"{int(max_hr)} bpm" if max_hr > 0 else "-- bpm")
    draw_small_stat(img, col3_x - 100, stats3_y, "Max Elevation", f"{int(max_elevation)} m")
    
    # Alt bilgi
    footer_y = H - 60
    draw_text(img, "Generated with VeloMetrics", (W//2 - 180, footer_y), 
             FONT_CONFIG.get('font_face_small'), 0.6, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)
    
    return img


def draw_stat_box(img, x, y, w, h, title, value, unit):
    """Büyük istatistik kutusu çiz"""
    # Arka plan
    draw_concave_rect_fast(img, x, y, w, h, BORDER_RADIUS['panel_corner'], OPACITY['panel_bg_alpha'])
    
    # Başlık
    title_y = y + 30
    draw_text(img, title, (x + w//2 - len(title)*8, title_y), 
             FONT_CONFIG.get('font_face_title'), 0.5, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)
    
    # Değer
    value_y = y + 75
    draw_text(img, value, (x + w//2 - len(value)*15, value_y), 
             FONT_CONFIG.get('font_face_value'), 1.2, COLORS['text_main'], 2.0, line_type=cv2.LINE_AA)
    
    # Birim
    if unit:
        unit_y = y + 105
        draw_text(img, unit, (x + w//2 - len(unit)*6, unit_y), 
                 FONT_CONFIG.get('font_face_unit'), 0.5, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)


def draw_small_stat(img, x, y, label, value):
    """Küçük istatistik satırı çiz"""
    # Label
    draw_text(img, label, (x, y), 
             FONT_CONFIG.get('font_face_title'), 0.45, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)
    
    # Value
    draw_text(img, value, (x, y + 30), 
             FONT_CONFIG.get('font_face_value'), 0.7, COLORS['text_main'], 1.5, line_type=cv2.LINE_AA)


if __name__ == "__main__":
    print("✅ Summary module loaded")
