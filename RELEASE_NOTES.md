# 🎉 VeloMetrics v6.0 - GUI Edition Release

## 📦 İndirme / Download

### Linux

**AppImage (Önerilen / Recommended):**
- Dosya: `VeloMetrics-x86_64.AppImage` (129 MB)
- Tek dosya, tüm Linux dağıtımlarında çalışır
- Python kurulumu gerekmez

**Binary:**
- Dosya: `dist/VeloMetrics` (130 MB)
- Doğrudan çalıştırılabilir

### Windows

**Executable:**
- Dosya: `VeloMetrics.exe` (yakında)
- Windows 7+ uyumlu
- Python kurulumu gerekmez

## 🆕 Yeni Özellikler / New Features

### 🎨 GUI Uygulaması
- **PyQt5 tabanlı modern arayüz**
- Görsel dosya seçici
- Gerçek zamanlı ayar yapılandırması
- Progress bar ve render hızı göstergesi
- Start/Pause/Stop kontrolleri

### 📦 Standalone Executable
- **Sistem Python'u gerektirmez**
- Tüm bağımlılıklar dahil (OpenCV, MoviePy, GPX parser)
- Tek dosya, taşınabilir
- USB'den çalıştırılabilir

### 🎮 Render Kontrolü
- **Başlat/Duraklat/Durdur**
- Render işlemini istediğiniz zaman duraklatın
- Güvenli iptal mekanizması
- Kaynak yönetimi

### 📊 İlerleme Takibi
- **Gerçek zamanlı bilgi**
- Progress bar (%0-100)
- Render hızı (fps)
- Durum mesajları

## 🎯 Kullanım / Usage

### Hızlı Başlangıç / Quick Start

1. **Executable'ı çalıştır:**
   ```bash
   chmod +x VeloMetrics-x86_64.AppImage
   ./VeloMetrics-x86_64.AppImage
   ```

2. **Dosyaları seç:**
   - Video: MP4, MOV, AVI
   - GPX: GPS iz dosyası

3. **Ayarları yap:**
   - Yaş, ağırlık, bisiklet ağırlığı
   - Tema seçimi (6 tema)
   - Widget'ları aç/kapat (10 widget)

4. **Demo modu ile test et:**
   - İlk 30 saniye
   - Hızlı önizleme

5. **Render başlat:**
   - ▶️ Başlat butonu
   - İlerlemeyi izle
   - Çıktı dosyası otomatik oluşur

## 🎨 Temalar / Themes

- **classic** - Cam efektli klasik tasarım
- **minimal** - Minimalist, sadece yazı
- **neon** - Parlak neon renkler
- **retro** - 80'ler nostaljisi
- **sport** - Yarış teması
- **performance** - Maksimum hız

## 🎛️ Widget'lar / Widgets

- Yükseklik / Altitude
- Mesafe / Distance
- Kalp Atışı + Zonlar / Heart Rate + Zones
- Hız / Speed
- Eğim / Gradient
- Kadans / Cadence
- Güç / Power
- Eğim Grafiği / Elevation Profile
- Dönen Harita / Rotating Map
- İlerleme Çubuğu / Progress Bar

## 📊 Performans / Performance

### Render Hızları / Render Speeds

**1080p Video:**
- Ortalama: 15-30 fps
- Demo modu: 20-40 fps

**4K Video:**
- Ortalama: 5-15 fps
- Demo modu: 10-20 fps

*Hız donanıma bağlıdır / Speed depends on hardware*

### Optimizasyonlar / Optimizations

- Çoklu iş parçacığı / Multi-threading
- Gradient cache
- Frame buffer
- GPU hızlandırma (OpenCV)

## 🔧 Sistem Gereksinimleri / System Requirements

### Minimum

| Bileşen | Gereksinim |
|---------|------------|
| OS | Linux (Ubuntu 18.04+) |
| CPU | 2 cores, 2.0 GHz |
| RAM | 4 GB |
| Disk | 500 MB |

### Önerilen / Recommended

| Bileşen | Gereksinim |
|---------|------------|
| OS | Linux (Ubuntu 20.04+) |
| CPU | 4+ cores, 3.0+ GHz |
| RAM | 8+ GB |
| Disk | 1 GB |
| GPU | CUDA destekli (opsiyonel) |

## 🐛 Bilinen Sorunlar / Known Issues

1. **İlk açılış yavaş olabilir** - Normal, executable açılıyor
2. **Büyük videolarda yüksek bellek kullanımı** - 4K+ videolar için 8GB+ RAM önerilir
3. **Bazı Linux dağıtımlarında ek kütüphane gerekebilir:**
   ```bash
   sudo apt-get install libxcb-xinerama0 libxkbcommon-x11-0
   ```

## 🔄 Önceki Versiyondan Farklar / Changes from Previous Version

### v5.0 → v6.0

**Eklenenler / Added:**
- ✅ GUI uygulaması
- ✅ Standalone executable
- ✅ Render kontrolü (pause/stop)
- ✅ Progress tracking
- ✅ AppImage desteği

**Korunanlar / Preserved:**
- ✅ Tüm v5 özellikleri
- ✅ CLI modu (video_renderer.py)
- ✅ Config dosyası desteği
- ✅ Docker/Podman desteği

**İyileştirmeler / Improved:**
- ⚡ Daha hızlı başlangıç
- 🎨 Daha iyi kullanıcı deneyimi
- 📊 Daha detaylı ilerleme bilgisi
- 🔧 Daha kolay kurulum

## 📚 Dokümantasyon / Documentation

- **README.md** - Genel bilgi ve özellikler
- **QUICKSTART.md** - 5 dakikada başlangıç
- **BUILD.md** - Kendi executable'ınızı oluşturun
- **GUI_FEATURES.md** - GUI detaylı rehber
- **CHANGELOG.md** - Tüm değişiklikler
- **BUILD_SUCCESS.md** - Build sonuçları

## 🤝 Katkıda Bulunma / Contributing

Projeye katkıda bulunmak isterseniz:

1. Fork yapın
2. Feature branch oluşturun
3. Değişikliklerinizi yapın
4. Pull request gönderin

**Öncelikli alanlar:**
- Windows executable desteği
- macOS desteği
- Yeni temalar
- Yeni widget'lar
- Performans iyileştirmeleri
- Dokümantasyon çevirileri

## 🙏 Teşekkürler / Thanks

- OpenCV ekibine
- MoviePy geliştiricilerine
- PyQt5 topluluğuna
- Tüm test kullanıcılarına
- Bisiklet topluluğuna

## 📞 İletişim / Contact

- **GitHub:** https://github.com/kocercan/VeloMetrics
- **Strava:** https://www.strava.com/athletes/30187784
- **Issues:** GitHub Issues sayfası

## 📄 Lisans / License

MIT License - Kişisel ve ticari kullanım için ücretsiz

---

## 🎬 Örnek Kullanım / Example Usage

### Senaryo 1: Hızlı Test

```bash
# AppImage'ı çalıştır
./VeloMetrics-x86_64.AppImage

# GUI'de:
1. Video seç: ride.mp4
2. GPX seç: ride.gpx
3. Demo modu: ✅ Aç
4. Tema: sport
5. Başlat → 30 saniye bekle → Tamamlandı!
```

### Senaryo 2: Tam Video

```bash
# AppImage'ı çalıştır
./VeloMetrics-x86_64.AppImage

# GUI'de:
1. Video seç: full_ride.mp4
2. GPX seç: full_ride.gpx
3. Kullanıcı ayarları: Yaş 35, Ağırlık 75kg
4. Tema: classic
5. Widget'lar: Hepsi açık
6. Demo modu: ❌ Kapat
7. Başlat → İlerlemeyi izle → Tamamlandı!
```

### Senaryo 3: Özel Ayarlar

```bash
# AppImage'ı çalıştır
./VeloMetrics-x86_64.AppImage

# GUI'de:
1. Video seç: race.mp4
2. GPX seç: race.gpx
3. Tema: neon
4. Widget'lar: Sadece hız, kalp, güç
5. Zaman offset: 420 saniye
6. Başlat → Render → Paylaş!
```

---

**Made with ❤️ for the cycling community** 🚴♂️🎥

**Release Date:** December 6, 2024
**Version:** 6.0.0
**Codename:** GUI Edition
