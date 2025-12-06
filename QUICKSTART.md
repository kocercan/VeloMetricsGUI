# 🚀 VeloMetrics - Hızlı Başlangıç / Quick Start

## 🎯 En Kolay Yol / Easiest Way

### 1️⃣ GUI Uygulamasını Çalıştır / Run GUI Application

**Linux:**
```bash
./run_gui.sh
```

**Windows:**
```
run_gui.bat
```

veya Python ile / or with Python:
```bash
python3 gui_app.py
```

### 2️⃣ Dosyaları Seç / Select Files

- 📹 Video dosyası seç (MP4, MOV, AVI)
- 📍 GPX dosyası seç

### 3️⃣ Ayarları Yap / Configure Settings

**Kullanıcı Bilgileri / User Info:**
- Yaş / Age: 35
- Ağırlık / Weight: 75 kg
- Bisiklet / Bike: 10 kg
- Zaman Offset / Time Offset: 0 saniye

**Tema / Theme:**
- classic (varsayılan / default)
- minimal, neon, retro, sport, performance

**Widget'lar / Widgets:**
- ✅ İstediğiniz widget'ları seçin
- ❌ İstemediğinizi kaldırın

**Demo Modu / Demo Mode:**
- ✅ İlk test için açık tutun (30 saniye)
- ❌ Tam video için kapatın

### 4️⃣ Render Başlat / Start Render

- ▶️ **Başlat / Start** - Render'ı başlatır
- ⏸️ **Duraklat / Pause** - Geçici durdurur
- ⏹️ **Durdur / Stop** - İptal eder

### 5️⃣ İzle / Monitor

- 📊 Progress bar: %0-100
- ⚡ Render hızı: fps
- ✅ Tamamlandığında dosya adı gösterilir

---

## 🔨 Executable Oluşturma / Build Executable

### Neden? / Why?

- ✅ Python kurulumu gerekmez
- ✅ Tüm bağımlılıklar dahil
- ✅ Tek dosya, taşınabilir
- ✅ Hızlı başlatma

### Nasıl? / How?

**Linux:**
```bash
./build.sh
```

**Windows:**
```
build.bat
```

**Çıktı / Output:**
- Windows: `dist/VeloMetrics.exe`
- Linux: `dist/VeloMetrics` veya `VeloMetrics-x86_64.AppImage`

---

## 📋 Gereksinimler / Requirements

### GUI Çalıştırmak İçin / To Run GUI:

**Seçenek 1: Executable (Önerilen)**
- Hiçbir şey gerekmez! / Nothing needed!
- Sadece indir ve çalıştır / Just download and run

**Seçenek 2: Python**
```bash
pip install -r requirements-gui.txt
```

Gerekli paketler / Required packages:
- PyQt5 (GUI)
- opencv-python (Video)
- moviepy (Video processing)
- gpxpy (GPX parsing)
- numpy, geopy, tqdm

---

## 🎨 GUI Özellikleri / GUI Features

### ✅ Kolay Kullanım / Easy to Use
- Dosya seçici / File picker
- Görsel ayarlar / Visual settings
- Gerçek zamanlı önizleme / Real-time preview

### ⚙️ Tam Kontrol / Full Control
- Tüm config.py ayarları / All config.py settings
- Tema değiştirme / Theme switching
- Widget açma/kapama / Widget toggle

### 📊 İlerleme Takibi / Progress Tracking
- Progress bar
- Render hızı (fps)
- Kalan süre tahmini / Time remaining estimate

### 🎮 Render Kontrolü / Render Control
- Başlat / Start
- Duraklat / Pause
- Durdur / Stop
- Devam ettir / Resume

---

## 🆚 GUI vs CLI

| Özellik / Feature | GUI | CLI (video_renderer.py) |
|-------------------|-----|-------------------------|
| Kullanım / Usage | ⭐⭐⭐⭐⭐ Çok Kolay | ⭐⭐⭐ Orta |
| Ayar Yapma / Config | Görsel / Visual | Dosya düzenleme / File edit |
| İlerleme / Progress | Gerçek zamanlı / Real-time | Terminal çıktısı / Terminal |
| Duraklat / Pause | ✅ Var | ❌ Yok |
| Tema Önizleme / Theme Preview | ✅ Var | ❌ Yok |
| Hız / Speed | Aynı / Same | Aynı / Same |

---

## 💡 İpuçları / Tips

1. **İlk test için demo modu kullan**
   - 30 saniye hızlı test
   - Ayarları kontrol et
   - Sonra tam video

2. **Zaman offset'i ayarla**
   - GPS video'dan önce başladıysa: pozitif değer
   - GPS video'dan sonra başladıysa: negatif değer
   - Örnek: GPS 7 dakika önce = 420 saniye

3. **Gereksiz widget'ları kapat**
   - Daha hızlı render
   - Daha temiz görünüm
   - Daha az CPU kullanımı

4. **Tema seç**
   - classic: Klasik cam efekti
   - minimal: Sadece yazı, arka plan yok
   - sport: Yarış teması
   - performance: En hızlı render

---

## 🐛 Sorun Giderme / Troubleshooting

### GUI açılmıyor / GUI won't open

**Linux:**
```bash
# Bağımlılıkları kontrol et
pip3 install --upgrade PyQt5
sudo apt-get install python3-pyqt5

# Çalıştır
python3 gui_app.py
```

**Windows:**
```
pip install --upgrade PyQt5
python gui_app.py
```

### "File not found" hatası

- Dosya yollarını kontrol et
- Dosyaların var olduğundan emin ol
- Tam yol kullan (örn: /home/user/video.mp4)

### Render çok yavaş

- Demo modunu aç (30s test)
- Gereksiz widget'ları kapat
- 'performance' temasını seç
- Video çözünürlüğünü düşür

### Executable çalışmıyor

**Linux:**
```bash
chmod +x VeloMetrics
./VeloMetrics
```

**Windows:**
- Antivirus'ü geçici kapat
- "Run anyway" seç
- Veya güvenli listeye ekle

---

## 📞 Yardım / Help

- 📖 Detaylı dokümantasyon: [README.md](README.md)
- 🔨 Build rehberi: [BUILD.md](BUILD.md)
- 🐛 Sorun bildir: GitHub Issues
- 💬 Strava: https://www.strava.com/athletes/30187784

---

**Kolay gelsin! / Good luck!** 🚴♂️🎥
