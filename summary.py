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


def calculate_calories_advanced(data_handler, duration_minutes, weight_kg, gender='male', user_age=35):
    """
    Gelişmiş kalori hesaplama - sadece video süresindeki verileri kullanarak
    
    Args:
        data_handler: DataHandler instance
        duration_minutes: Video süresi (dakika)
        weight_kg: Ağırlık (kg)
        gender: Cinsiyet ('male' veya 'female')
        user_age: Yaş
    
    Returns:
        float: Yakılan kalori (kcal)
    """
    # Sadece video süresindeki verileri al
    video_points = []
    start_time = data_handler.points[0]['t'] if data_handler.points else None
    if not start_time:
        return duration_minutes * 8
    
    end_time = start_time + timedelta(seconds=duration_minutes * 60)
    
    for point in data_handler.points:
        if start_time <= point['t'] <= end_time:
            video_points.append(point)
    
    if not video_points:
        return duration_minutes * 8
    
    total_calories = 0
    
    # Güç verileri varsa (en doğru yöntem)
    power_values = [p.get('power', 0) for p in video_points if p.get('power') and p.get('power', 0) > 0]
    if power_values:
        # Güç bazlı kalori: 1 watt = ~12.6 kJ/saat = ~3 kcal/saat
        avg_power = sum(power_values) / len(power_values)
        total_calories = (avg_power * duration_minutes / 60) * 3.6  # kcal
        return max(total_calories, duration_minutes * 5)
    
    # Kalp atışı verileri varsa
    hr_values = [p.get('hr', 0) for p in video_points if p.get('hr') and p.get('hr', 0) > 0]
    if hr_values and len(hr_values) > 10:
        # Zaman bazlı kalori hesaplama
        max_hr = 220 - user_age
        
        for i, point in enumerate(video_points[:-1]):
            hr = point.get('hr', 0)
            if hr and hr > 0:
                # Zaman aralığı hesapla
                dt = (video_points[i+1]['t'] - point['t']).total_seconds() / 60  # dakika
                
                # HR zon bazlı kalori oranı
                hr_percent = hr / max_hr
                if hr_percent < 0.6:  # Zon 1-2: Düşük yoğunluk
                    cal_rate = weight_kg * 0.15  # kcal/dk
                elif hr_percent < 0.7:  # Zon 3: Orta yoğunluk
                    cal_rate = weight_kg * 0.20
                elif hr_percent < 0.8:  # Zon 4: Yüksek yoğunluk
                    cal_rate = weight_kg * 0.25
                else:  # Zon 5: Maksimum yoğunluk
                    cal_rate = weight_kg * 0.30
                
                # Cinsiyet düzeltmesi
                if gender == 'female':
                    cal_rate *= 0.9
                
                total_calories += cal_rate * dt
        
        return max(total_calories, duration_minutes * 5)
    
    # Hız ve yükseklik bazlı tahmin
    speeds = []
    elevation_gain = 0
    
    for i in range(1, len(video_points)):
        dt = (video_points[i]['t'] - video_points[i-1]['t']).total_seconds()
        if dt > 0:
            dist = video_points[i].get('seg_dist', 0)
            speed = (dist / dt) * 3.6  # km/h
            if 0 < speed < 80:
                speeds.append(speed)
            
            # Yükseklik kazancı
            if video_points[i].get('ele') and video_points[i-1].get('ele'):
                ele_diff = video_points[i]['ele'] - video_points[i-1]['ele']
                if ele_diff > 0:
                    elevation_gain += ele_diff
    
    if speeds:
        avg_speed = sum(speeds) / len(speeds)
        
        # Hız bazlı kalori (MET değerleri)
        if avg_speed < 16:  # <16 km/h: 4 MET
            met_value = 4.0
        elif avg_speed < 20:  # 16-19 km/h: 6 MET
            met_value = 6.0
        elif avg_speed < 24:  # 20-24 km/h: 8 MET
            met_value = 8.0
        elif avg_speed < 28:  # 25-28 km/h: 10 MET
            met_value = 10.0
        else:  # >28 km/h: 12 MET
            met_value = 12.0
        
        # Yükseklik bonusu (her 100m için +0.5 MET)
        met_value += (elevation_gain / 100) * 0.5
        
        # Kalori = MET * kg * saat
        total_calories = met_value * weight_kg * (duration_minutes / 60)
        
        # Cinsiyet düzeltmesi
        if gender == 'female':
            total_calories *= 0.9
        
        return max(total_calories, duration_minutes * 5)
    
    # Hiçbir veri yoksa varsayılan
    return duration_minutes * 8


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
    
    # Kalori hesapla (gelişmiş yöntem)
    calories = calculate_calories_advanced(data_handler, total_duration / 60, rider_weight, gender)
    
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
    
    # Harita ve elevation profili (üst kısım)
    map_section_y = 360
    
    # Sol taraf: Harita
    map_x = 60
    map_y = map_section_y
    map_w = W // 2 - 80
    map_h = 240  # 200 * 1.2
    draw_route_map(img, map_x, map_y, map_w, map_h, data_handler)
    
    # Sağ taraf: Elevation profili
    elev_x = W // 2 + 20
    elev_y = map_section_y
    elev_w = W // 2 - 80
    elev_h = 240  # 200 * 1.2
    draw_elevation_profile(img, elev_x, elev_y, elev_w, elev_h, data_handler)
    
    # Alt kısım: İstatistikler (4 sütun)
    stats_y = map_section_y + 260
    stats_col_w = W // 4
    
    # Sütun 1
    draw_small_stat(img, 60, stats_y, "Avg Speed", f"{avg_speed:.1f} km/h")
    draw_small_stat(img, 60, stats_y + 70, "Max Speed", f"{max_speed:.1f} km/h")
    
    # Sütun 2
    draw_small_stat(img, stats_col_w + 60, stats_y, "Avg HR", f"{int(avg_hr)} bpm" if avg_hr > 0 else "-- bpm")
    draw_small_stat(img, stats_col_w + 60, stats_y + 70, "Max HR", f"{int(max_hr)} bpm" if max_hr > 0 else "-- bpm")
    
    # Sütun 3
    draw_small_stat(img, stats_col_w * 2 + 60, stats_y, "Elevation Gain", f"{int(elevation_gain)} m")
    draw_small_stat(img, stats_col_w * 2 + 60, stats_y + 70, "Max Elevation", f"{int(max_elevation)} m")
    
    # Sütun 4
    draw_small_stat(img, stats_col_w * 3 + 60, stats_y, "Min Elevation", f"{int(min_elevation)} m")
    draw_small_stat(img, stats_col_w * 3 + 60, stats_y + 70, "Gradient", f"{elevation_gain/total_distance:.1f} m/km" if total_distance > 0 else "-- m/km")
    
    # Alt bilgi
    footer_y = H - 40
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


def draw_route_map(img, x, y, w, h, data_handler):
    """Rota haritası çiz"""
    # Arka plan kutusu
    draw_concave_rect_fast(img, x, y, w, h, BORDER_RADIUS['panel_corner'], OPACITY['panel_bg_alpha'])
    
    # Başlık
    draw_text(img, "ROUTE MAP", (x + 20, y + 25), 
             FONT_CONFIG.get('font_face_title'), 0.5, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)
    
    # GPS noktalarını al
    points = data_handler.points
    if len(points) < 2:
        draw_text(img, "No GPS data", (x + w//2 - 60, y + h//2), 
                 FONT_CONFIG.get('font_face_title'), 0.5, COLORS['text_sub'], 1.0)
        return
    
    # Koordinat sınırlarını bul
    lats = [p['lat'] for p in points]
    lons = [p['lon'] for p in points]
    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)
    
    # Harita alanı (padding ile)
    map_padding = 15
    map_x = x + map_padding
    map_y = y + 35
    map_w = w - 2 * map_padding
    map_h = h - 40
    
    # Koordinatları harita alanına dönüştür
    def coord_to_pixel(lat, lon):
        if max_lat == min_lat or max_lon == min_lon:
            return map_x + map_w//2, map_y + map_h//2
        
        px = map_x + int((lon - min_lon) / (max_lon - min_lon) * map_w)
        py = map_y + int((max_lat - lat) / (max_lat - min_lat) * map_h)
        return px, py
    
    # Rota çizgisini oluştur
    route_points = []
    for point in points[::max(1, len(points)//200)]:  # Performans için nokta sayısını azalt
        px, py = coord_to_pixel(point['lat'], point['lon'])
        route_points.append([px, py])
    
    if len(route_points) > 1:
        route_array = np.array(route_points, np.int32)
        
        # Gölge efekti
        shadow_points = route_array + 2
        cv2.polylines(img, [shadow_points], False, (20, 20, 20), 6, cv2.LINE_AA)
        
        # Ana rota çizgisi (gradient efekti için segmentler halinde)
        for i in range(len(route_array) - 1):
            progress = i / (len(route_array) - 1)
            # Başlangıçtan bitişe renk geçişi
            start_color = COLORS.get('route_start', (0, 255, 0))  # Yeşil
            end_color = COLORS.get('route_end', (0, 0, 255))      # Kırmızı
            
            # Renk interpolasyonu
            color = [
                int(start_color[0] * (1 - progress) + end_color[0] * progress),
                int(start_color[1] * (1 - progress) + end_color[1] * progress),
                int(start_color[2] * (1 - progress) + end_color[2] * progress)
            ]
            
            cv2.line(img, tuple(route_array[i]), tuple(route_array[i + 1]), color, 4, cv2.LINE_AA)
        
        # Başlangıç noktası (yeşil daire)
        start_point = tuple(route_array[0])
        cv2.circle(img, start_point, 8, (0, 0, 0), -1)  # Gölge
        cv2.circle(img, start_point, 6, (0, 255, 0), -1)  # Yeşil
        cv2.circle(img, start_point, 6, (255, 255, 255), 2)  # Beyaz kenar
        
        # Bitiş noktası (kırmızı daire)
        end_point = tuple(route_array[-1])
        cv2.circle(img, end_point, 8, (0, 0, 0), -1)  # Gölge
        cv2.circle(img, end_point, 6, (0, 0, 255), -1)  # Kırmızı
        cv2.circle(img, end_point, 6, (255, 255, 255), 2)  # Beyaz kenar
        
        # Mesafe göstergesi
        distance_text = f"{data_handler.total_route_m/1000:.1f} km"
        draw_text(img, distance_text, (x + w - 80, y + h - 20), 
                 FONT_CONFIG.get('font_face_small'), 0.4, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)


def draw_elevation_profile(img, x, y, w, h, data_handler):
    """Yükseklik profili çiz"""
    # Arka plan kutusu
    draw_concave_rect_fast(img, x, y, w, h, BORDER_RADIUS['panel_corner'], OPACITY['panel_bg_alpha'])
    
    # Başlık
    draw_text(img, "ELEVATION PROFILE", (x + 20, y + 25), 
             FONT_CONFIG.get('font_face_title'), 0.5, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)
    
    # Yükseklik verileri
    points = data_handler.points
    if len(points) < 2:
        draw_text(img, "No elevation data", (x + w//2 - 80, y + h//2), 
                 FONT_CONFIG.get('font_face_title'), 0.5, COLORS['text_sub'], 1.0)
        return
    
    elevations = [p['ele'] for p in points]
    min_ele = min(elevations)
    max_ele = max(elevations)
    
    # Grafik alanı
    graph_padding = 20
    graph_x = x + graph_padding
    graph_y = y + 40
    graph_w = w - 2 * graph_padding
    graph_h = h - 60
    
    # Yükseklik noktalarını çiz
    if max_ele > min_ele:
        profile_points = []
        for i, ele in enumerate(elevations[::max(1, len(elevations)//100)]):
            px = graph_x + int(i * graph_w / (len(elevations[::max(1, len(elevations)//100)]) - 1))
            py = graph_y + graph_h - int((ele - min_ele) / (max_ele - min_ele) * graph_h)
            profile_points.append([px, py])
        
        if len(profile_points) > 1:
            # Gradient fill
            profile_array = np.array(profile_points, np.int32)
            
            # Alt çizgi ekle (fill için)
            bottom_points = [[graph_x, graph_y + graph_h], [graph_x + graph_w, graph_y + graph_h]]
            fill_points = np.concatenate([profile_array, bottom_points[::-1]])
            
            # Gradient fill
            cv2.fillPoly(img, [fill_points.astype(np.int32)], COLORS.get('elevation_fill', (100, 150, 255, 100)))
            
            # Profil çizgisi
            cv2.polylines(img, [profile_array], False, COLORS.get('elevation_line', (0, 200, 255)), 3, cv2.LINE_AA)
    
    # Min/Max değerleri
    draw_text(img, f"{int(min_ele)}m", (x + w - 60, y + h - 10), 
             FONT_CONFIG.get('font_face_small'), 0.4, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)
    draw_text(img, f"{int(max_ele)}m", (x + w - 60, y + 45), 
             FONT_CONFIG.get('font_face_small'), 0.4, COLORS['text_sub'], 1.0, line_type=cv2.LINE_AA)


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
