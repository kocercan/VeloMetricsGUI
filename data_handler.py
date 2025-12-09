# ================================================================
#  GPX VE VERİ İŞLEME MODÜLÜ (data_handler.py)
#  ================================================================
#  İçerik:
#  - GPX dosyası parsing (koordinat, yükseklik, HR, Kadans)
#  - Veri interpolasyon (video frame'lerine uyarla)
#  - Heart Rate Zone hesaplaması
#  - Navigasyon (heading, gradyan, hız)
#  ================================================================

import gpxpy
import numpy as np
from datetime import timedelta
from geopy.distance import geodesic
import math
from config import HR_ZONES, ZAMAN_OFFSET_SANIYE, POWER_ZONES, USER_FTP


# ================================================================
#  GPX PARSER
#  ================================================================

def parse_gpx(file_path):
    """
    GPX dosyasını parse et ve waypoint'ler listesini döndür.
    
    Her waypoint'te:
    - Zaman (t)
    - Konum (lat, lon)
    - Yükseklik (ele)
    - Kalp atış hızı (hr) - varsa
    - Kadans (cad) - varsa
    - Güç (power) - varsa
    - Kümülatif mesafe (cum_dist)
    
    Args:
        file_path (str): GPX dosyasının yolu
    
    Returns:
        list: Waypoint'ler listesi (dict)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            gpx = gpxpy.parse(f)
    except FileNotFoundError:
        print(f"❌ ERROR: '{file_path}' not found.")
        return []
    
    points = []
    total_dist = 0.0
    prev = None

    # Track'leri ve segment'leri parse et
    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                hr = None
                cad = None
                power = None
                temp = None
                
                # Extension verilerini ara (kalp atış, kadans, güç, sıcaklık)
                if point.extensions:
                    for ext in point.extensions:
                        for child in ext:
                            tag_lower = child.tag.lower()
                            
                            # Kalp atış hızı ara
                            if 'hr' in tag_lower:
                                try:
                                    hr = int(child.text)
                                except (ValueError, TypeError):
                                    pass
                            
                            # Kadans ara
                            if 'cad' in tag_lower:
                                try:
                                    cad = int(child.text)
                                except (ValueError, TypeError):
                                    pass
                            
                            # Güç ara (power, watts)
                            if 'power' in tag_lower or 'watts' in tag_lower:
                                try:
                                    power = int(child.text)
                                except (ValueError, TypeError):
                                    pass
                            
                            # Sıcaklık ara (atemp, temp)
                            if 'atemp' in tag_lower or 'temp' in tag_lower:
                                try:
                                    temp = float(child.text)
                                except (ValueError, TypeError):
                                    pass
                
                # Mesafe hesapla (segment distance) - expensive geodesic called only once at parse time
                if prev:
                    d = geodesic(
                        (prev['lat'], prev['lon']),
                        (point.latitude, point.longitude)
                    ).meters
                    total_dist += d
                else:
                    d = 0.0
                
                # Waypoint kaydını ekle
                points.append({
                    't': point.time,
                    'lat': point.latitude,
                    'lon': point.longitude,
                    'ele': point.elevation or 0,
                    'hr': hr,
                    'cad': cad,
                    'power': power,
                    'temp': temp,
                    'cum_dist': total_dist,
                    'seg_dist': d
                })
                
                prev = {'lat': point.latitude, 'lon': point.longitude}
    
    if not points:
        print(f"⚠️  Warning: No data found in GPX file!")
        return []
    
    print(f"✅ GPX parsed: {len(points)} waypoints, {total_dist/1000:.2f} km")
    return points


# ================================================================
#  HEART RATE ZONE SİSTEMİ
#  ================================================================

def get_hr_zone(hr):
    """
    Kalp atış hızına göre zone (1-5) belirle.
    
    Zone detayları config.HR_ZONES'de tanımlanmış.
    
    Args:
        hr (float/int): Kalp atış hızı (bpm)
    
    Returns:
        tuple: (zone_number, zone_color, zone_text)
        Örnek: (2, (100, 200, 100), "ZONE 2 - Endurance")
    """
    from config import COLORS
    
    if not hr or hr == 0:
        # Veri yok
        return None, (128, 128, 128), "---"
    
    # Zone'u belirle (min <= hr < max)
    for zone_num in range(1, 6):
        zone_info = HR_ZONES[zone_num]
        if zone_info['min'] <= hr < zone_info['max']:
            zone_color = COLORS[f'zone{zone_num}']
            return zone_num, zone_color, zone_info['name']
    
    # hr >= 300'ün üzeri (acil durum)
    return 5, COLORS['zone5'], HR_ZONES[5]['name']


# ================================================================
#  POWER ZONE SİSTEMİ
#  ================================================================

def get_power_zone(power):
    """
    Güç değerine göre zone (1-6) belirle.
    
    Zone detayları config.POWER_ZONES'de tanımlanmış.
    
    Args:
        power (float/int): Güç (Watt)
    
    Returns:
        tuple: (zone_number, zone_color, zone_text, ftp_percent)
        Örnek: (3, (255, 150, 0), "ZONE 3", 85)
    """
    from config import COLORS, POWER_ZONES, USER_FTP
    
    if not power or power == 0:
        return None, (128, 128, 128), "---", None
    
    if not POWER_ZONES:
        # FTP tanımlı değil
        return None, COLORS.get('accent', (0, 255, 255)), "---", None
    
    # Zone'u belirle
    for zone_num in range(1, 7):
        zone_info = POWER_ZONES[zone_num]
        if zone_info['min'] <= power < zone_info['max']:
            zone_color = COLORS.get(f'power_zone{zone_num}', COLORS.get(f'zone{min(zone_num, 5)}', (128, 128, 128)))
            ftp_percent = int((power / USER_FTP) * 100) if USER_FTP else None
            return zone_num, zone_color, zone_info['name'], ftp_percent
    
    # power > max
    zone_color = COLORS.get('power_zone6', COLORS.get('zone5', (255, 0, 0)))
    ftp_percent = int((power / USER_FTP) * 100) if USER_FTP else None
    return 6, zone_color, POWER_ZONES[6]['name'], ftp_percent


# ================================================================
#  NAVİGASYON VE HESAPlAMALAR
#  ================================================================

def calculate_heading(points, idx):
    """
    Bisikletçinin hareket yönünü (heading) hesapla.
    
    Önceki ve sonraki point'ler arasındaki açı.
    
    Args:
        points (list): Tüm waypoint'ler
        idx (int): Mevcut waypoint index
    
    Returns:
        float: Yön açısı (derece, 0-360)
    """
    if idx <= 0 or idx >= len(points) - 1:
        return 0
    
    p1 = points[idx - 1]
    p2 = points[idx + 1]
    
    dlat = p2['lat'] - p1['lat']
    dlon = p2['lon'] - p1['lon']
    
    # atan2: dlon/dlat oranından açı hesapla
    angle = math.atan2(dlon, dlat)
    heading = math.degrees(angle)
    
    return heading


def calculate_power(speed_kmh, grade_percent, weight_kg=75, bike_kg=10):
    """
    Strava benzeri güç hesaplama (Watt).
    
    Fizik formülü:
    P = (F_gravity + F_rolling + F_aero) * velocity
    
    Args:
        speed_kmh (float): Hız (km/h)
        grade_percent (float): Eğim yüzdesi
        weight_kg (float): Bisikletçi ağırlığı (kg)
        bike_kg (float): Bisiklet ağırlığı (kg)
    
    Returns:
        float: Güç (Watt)
    """
    from config import POWER_CONFIG
    
    if speed_kmh <= 0:
        return 0
    
    # Hızı m/s'ye çevir
    speed_ms = speed_kmh / 3.6
    
    # Toplam ağırlık
    total_weight = weight_kg + bike_kg
    
    # Yerçekimi kuvveti (eğim)
    grade_rad = math.atan(grade_percent / 100)
    f_gravity = total_weight * 9.81 * math.sin(grade_rad)
    
    # Yuvarlanma direnci
    f_rolling = total_weight * 9.81 * math.cos(grade_rad) * POWER_CONFIG['crr']
    
    # Aerodinamik direnç
    # Rüzgar etkisi dahil
    effective_speed = speed_ms + POWER_CONFIG['wind_speed']
    f_aero = 0.5 * POWER_CONFIG['air_density'] * POWER_CONFIG['cda'] * (effective_speed ** 2)
    
    # Toplam kuvvet
    total_force = f_gravity + f_rolling + f_aero
    
    # Güç = Kuvvet × Hız
    power_wheel = total_force * speed_ms
    
    # Drivetrain kayıpları
    power_pedal = power_wheel / POWER_CONFIG['drivetrain_efficiency']
    
    return max(0, power_pedal)


# ================================================================
#  TEMEL VERİ KUESSENTİ
#  ================================================================

class DataHandler:
    """
    GPX verilerini yönet ve video frame'lerine göre interpolasyon yap.
    
    Temel görevler:
    - GPX dosyasını yükle
    - Video zamanı → GPX zamanına dönüştür
    - Verilleri interpolasyon yap (doğrusal)
    - Dinamik metrikler hesapla (hız, eğim, heading)
    """
    
    def __init__(self, gpx_file_path, time_offset_seconds=0):
        """
        DataHandler'ı initialize et.
        
        Args:
            gpx_file_path (str): GPX dosyasının yolu
            time_offset_seconds (int): Zaman offset (saniye)
        """
        self.time_offset = time_offset_seconds
        self.points = parse_gpx(gpx_file_path)
        
        if not self.points:
            raise ValueError("❌ GPX file is empty or invalid!")
        
        # GPX start time
        self.gpx_start = self.points[0]['t']
        
        # Total route distance
        self.total_route_m = self.points[-1]['cum_dist']
        
        # Power smoothing cache
        self.power_history = []
        self.power_3s_history = []
        self.power_10s_history = []
        self.power_30s_history = []
        
        # Index cache for faster lookup
        self.last_idx = 0
        
        # GPX'te power verisi var mı kontrol et
        self.has_gpx_power = any(point.get('power') is not None for point in self.points)
        if self.has_gpx_power:
            print(f"✅ GPX file contains power data")
        
        print(f"📊 Data Summary:")
        print(f"   • Start: {self.gpx_start}")
        print(f"   • End: {self.points[-1]['t']}")
        print(f"   • Total Distance: {self.total_route_m/1000:.2f} km")
    
    def get_data(self, t_video):
        """
        Video zamanına göre tüm verileri interpolasyon yap.
        
        Args:
            t_video (float): Video zamanı (saniye)
        
        Returns:
            dict: İnterpolasyon yapılmış veri
                - lat, lon: Konum
                - ele: Yükseklik
                - hr: Kalp atış hızı
                - cad: Kadans
                - speed: Hız (km/h)
                - grade: Eğim (%)
                - cum_dist: Kümülatif mesafe
                - progress: Rota ilerlemesi (%)
                - idx: Mevcut waypoint index
                - heading: Hareket yönü (derece)
        """
        # GPX zamanını hesapla (offset ile)
        # Pozitif offset: GPX videodan ÖNCE başladı
        # Negatif offset: GPX videodan SONRA başladı
        target_time = self.gpx_start + timedelta(seconds=t_video + self.time_offset)
        
        # Başlangıçtan önce
        if target_time <= self.points[0]['t']:
            data = dict(self.points[0])
            data.update({
                'speed': 0,
                'grade': 0,
                'power': 0,
                'progress': 0,
                'idx': 0,
                'heading': 0
            })
            return data
        
        # Bitiş sonrası
        if target_time >= self.points[-1]['t']:
            data = dict(self.points[-1])
            data.update({
                'speed': 0,
                'grade': 0,
                'power': 0,
                'progress': 100,
                'idx': len(self.points) - 1,
                'heading': 0
            })
            return data
        
        # İki point arasında interpolasyon yap (cached index'ten başla)
        start_idx = max(0, self.last_idx - 5)  # Biraz geriye git güvenlik için
        
        for i in range(start_idx, len(self.points) - 1):
            p1, p2 = self.points[i], self.points[i + 1]
            
            # Hedef zaman bu iki point arasında mı?
            if p1['t'] <= target_time <= p2['t']:
                # Cache'i güncelle
                self.last_idx = i
                # Zaman oranı hesapla (0-1)
                total_sec = (p2['t'] - p1['t']).total_seconds()
                if total_sec == 0:
                    continue
                
                ratio = (target_time - p1['t']).total_seconds() / total_sec
                
                # Konum linear interpolasyon
                lat = p1['lat'] + ratio * (p2['lat'] - p1['lat'])
                lon = p1['lon'] + ratio * (p2['lon'] - p1['lon'])
                ele = p1['ele'] + ratio * (p2['ele'] - p1['ele'])
                
                # Kalp atış interpolasyon
                hr = None
                if p1['hr'] and p2['hr']:
                    hr = int(p1['hr'] + ratio * (p2['hr'] - p1['hr']))
                elif p1['hr']:
                    hr = p1['hr']
                elif p2['hr']:
                    hr = p2['hr']
                
                # Kadans interpolasyon
                cad = None
                if p1['cad'] and p2['cad']:
                    cad = int(p1['cad'] + ratio * (p2['cad'] - p1['cad']))
                elif p1['cad']:
                    cad = p1['cad']
                elif p2['cad']:
                    cad = p2['cad']
                
                # Sıcaklık interpolasyon
                temp = None
                if p1.get('temp') is not None and p2.get('temp') is not None:
                    temp = p1['temp'] + ratio * (p2['temp'] - p1['temp'])
                elif p1.get('temp') is not None:
                    temp = p1['temp']
                elif p2.get('temp') is not None:
                    temp = p2['temp']
                
                # Güç interpolasyon (GPX'ten varsa)
                gpx_power = None
                if p1.get('power') and p2.get('power'):
                    gpx_power = int(p1['power'] + ratio * (p2['power'] - p1['power']))
                elif p1.get('power'):
                    gpx_power = p1['power']
                elif p2.get('power'):
                    gpx_power = p2['power']
                
                # Hız hesapla (m/s → km/h) using precomputed segment distance
                dist_seg = p2.get('seg_dist', None)
                if dist_seg is None:
                    # fallback to geodesic if seg_dist not present
                    dist_seg = geodesic((p1['lat'], p1['lon']), (p2['lat'], p2['lon'])).meters
                speed = (dist_seg / total_sec) * 3.6
                
                # Eğim hesapla (%)
                if dist_seg > 5:  # Minimum mesafe
                    grade = (p2['ele'] - p1['ele']) / dist_seg * 100
                else:
                    grade = 0
                
                # Kümülatif mesafe
                cur_dist = p1['cum_dist'] + dist_seg * ratio
                
                # İlerleme yüzdesi
                progress = (cur_dist / self.total_route_m) * 100 if self.total_route_m > 0 else 0
                
                # Hareket yönü
                heading = calculate_heading(self.points, i)
                
                # Güç hesapla - GPX'ten varsa onu kullan, yoksa hesapla
                from config import POWER_CONFIG
                if POWER_CONFIG.get('use_gpx_power', True) and gpx_power is not None:
                    raw_power = gpx_power
                else:
                    raw_power = calculate_power(speed, grade)
                
                power = self._smooth_power(raw_power)
                power_3s = self._smooth_power_window(raw_power, self.power_3s_history, POWER_CONFIG['avg_window_3s'])
                power_10s = self._smooth_power_window(raw_power, self.power_10s_history, POWER_CONFIG['avg_window_10s'])
                power_30s = self._smooth_power_window(raw_power, self.power_30s_history, POWER_CONFIG['avg_window_30s'])
                
                return {
                    'lat': lat,
                    'lon': lon,
                    'ele': ele,
                    'hr': hr,
                    'cad': cad,
                    'temp': temp,
                    'speed': speed,
                    'grade': grade,
                    'power': power,
                    'power_3s': power_3s,
                    'power_10s': power_10s,
                    'power_30s': power_30s,
                    'cum_dist': cur_dist,
                    'progress': progress,
                    'idx': i,
                    'heading': heading
                }
        
        # Fallback (normal olmayacak)
        return {**self.points[0], 'speed': 0, 'grade': 0, 'power': 0, 'progress': 0, 'idx': 0, 'heading': 0}
    
    def get_elevation_range(self, idx, range_points):
        """
        Mevcut konumdan öncesindeki/sonrasındaki elevasyonu getir.
        
        Yükseklik profil grafiği için kullanılır.
        
        Args:
            idx (int): Merkez index
            range_points (int): Kaç point gösterilsin
        
        Returns:
            dict: min/max yükseklik ve point'ler
        """
        start_i = max(0, idx - range_points // 2)
        end_i = min(len(self.points), idx + range_points // 2)
        
        ele_values = [self.points[i]['ele'] for i in range(start_i, end_i)]
        
        return {
            'start_i': start_i,
            'end_i': end_i,
            'min': min(ele_values) if ele_values else 0,
            'max': max(ele_values) if ele_values else 0,
        }
    
    def has_data_type(self, data_type):
        """
        GPX dosyasında belirli bir veri tipinin var olup olmadığını kontrol et.
        
        Args:
            data_type (str): Kontrol edilecek veri tipi ('hr', 'cad', 'power', 'temp')
        
        Returns:
            bool: Veri tipi GPX'te varsa True
        """
        if data_type == 'hr':
            return any(point.get('hr') is not None for point in self.points)
        elif data_type == 'cad':
            return any(point.get('cad') is not None for point in self.points)
        elif data_type == 'power':
            return self.has_gpx_power
        elif data_type == 'temp':
            return any(point.get('temp') is not None for point in self.points)
        return False
    
    def _smooth_power(self, raw_power):
        """
        Güç değerini smooth et (exponential moving average).
        
        Args:
            raw_power (float): Ham güç değeri
        
        Returns:
            float: Smooth edilmiş güç değeri
        """
        from config import POWER_CONFIG
        
        # Sınırları uygula
        clamped_power = max(POWER_CONFIG['min_power'], 
                           min(POWER_CONFIG['max_power'], raw_power))
        
        # History'ye ekle
        self.power_history.append(clamped_power)
        
        # Window boyutunu sınırla
        window_size = POWER_CONFIG['smoothing_window']
        if len(self.power_history) > window_size:
            self.power_history = self.power_history[-window_size:]
        
        # Exponential moving average (son değerlere daha fazla ağırlık)
        if len(self.power_history) == 1:
            return self.power_history[0]
        
        weights = [0.5 ** (len(self.power_history) - i - 1) for i in range(len(self.power_history))]
        weighted_sum = sum(p * w for p, w in zip(self.power_history, weights))
        weight_sum = sum(weights)
        
        return weighted_sum / weight_sum
    
    def _smooth_power_window(self, raw_power, history, window_seconds):
        """
        Belirli bir zaman penceresi için güç ortalaması hesapla.
        
        Args:
            raw_power (float): Ham güç değeri
            history (list): Geçmiş değerler listesi
            window_seconds (int): Pencere boyutu (saniye)
        
        Returns:
            float: Ortalama güç değeri
        """
        from config import POWER_CONFIG
        
        clamped_power = max(POWER_CONFIG['min_power'], 
                           min(POWER_CONFIG['max_power'], raw_power))
        
        history.append(clamped_power)
        
        # Window boyutunu sınırla (saniye bazlı)
        if len(history) > window_seconds:
            history[:] = history[-window_seconds:]
        
        # Basit ortalama
        return sum(history) / len(history) if history else 0


if __name__ == "__main__":
    print("✅ Data handler module loaded")
    print("   • parse_gpx(file)")
    print("   • get_hr_zone(hr)")
    print("   • DataHandler class")
