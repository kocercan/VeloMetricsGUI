# 📝 VeloMetrics - Değişiklik Günlüğü / Changelog

## [v6.0.0] - GUI Edition - 2024-12-06

### 🎉 Yeni Özellikler / New Features

#### 🎨 GUI Uygulaması / GUI Application
- **PyQt5 tabanlı modern arayüz**
  - Görsel dosya seçici
  - Gerçek zamanlı ayar yapılandırması
  - Progress bar ve render hızı göstergesi
  - Start/Pause/Stop kontrolleri

#### 📦 Standalone Executable
- **PyInstaller entegrasyonu**
  - Windows: `.exe` desteği
  - Linux: Binary + AppImage desteği
  - Python kurulumu gerektirmez
  - Tüm bağımlılıklar dahil

#### 🎮 Render Kontrolü
- **Başlat/Duraklat/Durdur**
  - Render işlemini kontrol et
  - Geçici duraklat ve devam ettir
  - Güvenli iptal

#### 📊 İlerleme Takibi
- **Gerçek zamanlı bilgi**
  - Progress bar (%0-100)
  - Render hızı (fps)
  - Durum mesajları

### 🔧 İyileştirmeler / Improvements

#### 🚀 Performans
- Çoklu iş parçacığı desteği
- UI donmaları önlendi
- Bellek optimizasyonu

#### 📚 Dokümantasyon
- `QUICKSTART.md` - Hızlı başlangıç rehberi
- `BUILD.md` - Executable oluşturma rehberi
- `GUI_FEATURES.md` - GUI özellikleri detayları
- `README.md` güncellendi

#### 🛠️ Build Sistemi
- `build.sh` - Linux otomatik build
- `build.bat` - Windows otomatik build
- `run_gui.sh` - Linux launcher
- `run_gui.bat` - Windows launcher
- `velometrics.spec` - PyInstaller config
- `velometrics.desktop` - Linux desktop entry

### 📁 Yeni Dosyalar / New Files

```
VeloMetrics/
├── gui_app.py              # GUI uygulaması (YENİ)
├── build_executable.py     # Build script (YENİ)
├── build.sh                # Linux build (YENİ)
├── build.bat               # Windows build (YENİ)
├── run_gui.sh              # Linux launcher (YENİ)
├── run_gui.bat             # Windows launcher (YENİ)
├── velometrics.spec        # PyInstaller config (YENİ)
├── velometrics.desktop     # Desktop entry (YENİ)
├── requirements-gui.txt    # GUI dependencies (YENİ)
├── BUILD.md                # Build guide (YENİ)
├── QUICKSTART.md           # Quick start (YENİ)
├── GUI_FEATURES.md         # GUI features (YENİ)
└── CHANGELOG.md            # Bu dosya (YENİ)
```

### 🎯 Kullanım / Usage

**Eski yöntem (hala çalışıyor):**
```bash
python video_renderer.py
```

**Yeni yöntem (önerilen):**
```bash
python gui_app.py
# veya
./run_gui.sh  # Linux
run_gui.bat   # Windows
```

**Executable (Python gerekmez):**
```bash
./VeloMetrics              # Linux
VeloMetrics.exe            # Windows
VeloMetrics-x86_64.AppImage  # Linux AppImage
```

### 🔄 Geriye Dönük Uyumluluk / Backward Compatibility

- ✅ Tüm eski özellikler korundu
- ✅ `config.py` hala çalışıyor
- ✅ `video_renderer.py` hala kullanılabilir
- ✅ Docker/Podman desteği devam ediyor

### 🐛 Bilinen Sorunlar / Known Issues

- GUI ilk açılışta yavaş olabilir (normal)
- Büyük videolarda bellek kullanımı yüksek
- AppImage bazı Linux dağıtımlarında ek kütüphane gerektirebilir

### 📋 Yapılacaklar / TODO

- [ ] Drag & drop dosya desteği
- [ ] Tema önizleme
- [ ] Batch processing
- [ ] Video önizleme
- [ ] Otomatik zaman offset
- [ ] Profil kaydetme/yükleme

---

## [v5.0.0] - Pro Version - 2024-12-02

### Özellikler
- Modüler yapı
- 6 tema sistemi
- 10 widget
- Gelişmiş HUD
- Performans optimizasyonları

---

## [v4.0.0] - Advanced Features - 2024-11

### Özellikler
- Güç hesaplama
- Gelişmiş eğim grafiği
- Dönen harita
- Kalp atış zonları

---

## [v3.0.0] - Widget System - 2024-10

### Özellikler
- Widget sistemi
- Tema desteği
- Config dosyası

---

## [v2.0.0] - GPX Integration - 2024-09

### Özellikler
- GPX parsing
- Temel widget'lar
- Video overlay

---

## [v1.0.0] - Initial Release - 2024-08

### Özellikler
- Temel video işleme
- Basit overlay
- Demo modu

---

## 🔮 Gelecek Sürümler / Future Versions

### v6.1.0 (Planlanan)
- Drag & drop desteği
- Tema önizleme
- Video trimming
- Profil sistemi

### v7.0.0 (Planlanan)
- Batch processing
- Cloud rendering
- Strava entegrasyonu
- Sosyal medya paylaşım

---

**Versiyonlama / Versioning:** [Semantic Versioning](https://semver.org/)

**Format:** [Keep a Changelog](https://keepachangelog.com/)
