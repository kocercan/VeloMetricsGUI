# ⚡ Power Features - VeloMetrics

## 🆕 Yeni Özellikler / New Features

### 1. GPX Power Data Support
- **GPX dosyasından direkt power verisi okuma**
- Power meter'dan gelen gerçek watt değerleri kullanılır
- Eğer GPX'te power yoksa, otomatik hesaplama devreye girer

### 2. FTP (Functional Threshold Power) Integration
- **Opsiyonel FTP girişi** (GUI'de veya config.py'de)
- FTP değeri girildiğinde power zones otomatik hesaplanır
- %FTP göstergesi widget'ta görüntülenir

### 3. Power Zones (6 Zone System)
```
Zone 1: 0-55% FTP    - Active Recovery
Zone 2: 55-75% FTP   - Endurance
Zone 3: 75-90% FTP   - Tempo
Zone 4: 90-105% FTP  - Threshold
Zone 5: 105-120% FTP - VO2 Max
Zone 6: 120%+ FTP    - Anaerobic
```

### 4. Power Averaging Windows
- **3 saniye ortalama** - Anlık değişimleri görmek için
- **10 saniye ortalama** - Kısa interval'ler için
- **30 saniye ortalama** - Normalized power benzeri

### 5. Power Widget Enhancements
- Zone göstergesi (renkli bar)
- %FTP göstergesi
- Zone renklendirmesi (HR zones gibi)
- Smooth power değerleri

---

## 🔧 Kullanım / Usage

### GUI Kullanımı

1. **FTP Girişi:**
   ```
   User Settings > FTP (W): 250
   ```
   - 0 = FTP yok (zone gösterilmez)
   - >0 = FTP aktif (zones hesaplanır)

2. **Power Widget'ı Aktifleştir:**
   ```
   Widgets > ☑ Power
   ```

3. **GPX Dosyası Seç:**
   - Power meter verisi varsa otomatik kullanılır
   - Yoksa hesaplama yapılır

### Config.py Kullanımı

```python
# FTP ayarı
USER_FTP = 250  # Watt cinsinden FTP değeriniz

# Power zones otomatik hesaplanır
POWER_ZONES = calculate_power_zones(USER_FTP)

# Power config
POWER_CONFIG = {
    'use_gpx_power': True,      # GPX'ten power kullan
    'avg_window_3s': 3,         # 3s ortalama
    'avg_window_10s': 10,       # 10s ortalama
    'avg_window_30s': 30,       # 30s ortalama
    'smoothing_window': 15,     # Genel smoothing
}
```

---

## 📊 Power Data Format (GPX)

VeloMetrics aşağıdaki GPX extension formatlarını destekler:

```xml
<trkpt lat="41.0082" lon="28.9784">
  <ele>100</ele>
  <time>2024-01-01T10:00:00Z</time>
  <extensions>
    <power>250</power>  <!-- Garmin, Wahoo -->
    <!-- veya -->
    <watts>250</watts>  <!-- Alternatif format -->
  </extensions>
</trkpt>
```

**Desteklenen Cihazlar:**
- Garmin (power meter ile)
- Wahoo (power meter ile)
- Strava GPX export (power data ile)
- Diğer power meter uyumlu GPS cihazları

---

## 🎨 Power Zone Colors

Her temada farklı power zone renkleri:

**Classic Theme:**
- Zone 1: Açık Gri (Recovery)
- Zone 2: Yeşil (Endurance)
- Zone 3: Sarı (Tempo)
- Zone 4: Turuncu (Threshold)
- Zone 5: Kırmızı (VO2 Max)
- Zone 6: Mor (Anaerobic)

**Sport Theme:**
- Kırmızı-turuncu gradient
- Yüksek kontrast

**Neon Theme:**
- Parlak neon renkler
- Cyan-magenta-yellow

---

## 💡 Tips

1. **FTP Belirleme:**
   - 20 dakika test yapın
   - Ortalama watt'ın %95'i = FTP
   - Veya son yarış/antrenman verilerinizi kullanın

2. **GPX Power Data:**
   - Power meter bağlı GPS cihazı kullanın
   - Strava'dan export ederken "Include power data" seçin
   - Garmin Connect'ten export edin

3. **Hesaplanan Power:**
   - GPX'te power yoksa otomatik hesaplanır
   - Ağırlık, eğim, hız kullanılır
   - Gerçek power meter kadar doğru olmayabilir

4. **Zone Training:**
   - Zone 2: Uzun sürüşler (2-6 saat)
   - Zone 3: Tempo çalışmaları (20-60 dk)
   - Zone 4: Threshold interval'ler (8-20 dk)
   - Zone 5: VO2 Max interval'ler (3-8 dk)

---

## 🐛 Troubleshooting

### "Power verisi bulunamadı"
- GPX dosyanızda power extension'ı var mı kontrol edin
- `use_gpx_power: False` yaparak hesaplama moduna geçin

### "Zone gösterilmiyor"
- FTP değeri 0'dan büyük olmalı
- `USER_FTP = 250` gibi bir değer girin

### "Power değerleri çok yüksek/düşük"
- `POWER_CONFIG['min_power']` ve `max_power` ayarlayın
- Smoothing window'u artırın: `smoothing_window: 20`

---

## 📝 Changelog

**v1.0 - Power Features:**
- ✅ GPX power data parsing
- ✅ FTP integration
- ✅ 6-zone power system
- ✅ Power averaging (3s, 10s, 30s)
- ✅ Power widget with zones
- ✅ %FTP display
- ✅ Theme-based power zone colors

---

**Made with ❤️ for cyclists** 🚴♂️⚡
