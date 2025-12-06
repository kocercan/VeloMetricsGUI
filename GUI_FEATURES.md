# 🎨 VeloMetrics GUI - Özellikler / Features

## 📸 Ekran Görüntüsü / Screenshot

```
┌─────────────────────────────────────────────────────────┐
│  VeloMetrics - Video Renderer                           │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  📁 Dosyalar / Files                                     │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Video:  [your_video.mp4        ] [Seç]            │ │
│  │ GPX:    [your_route.gpx        ] [Seç]            │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  👤 Kullanıcı Ayarları / User Settings                   │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Yaş / Age:              [35  ]                     │ │
│  │ Ağırlık / Weight (kg):  [75.0]                     │ │
│  │ Bisiklet / Bike (kg):   [10.0]                     │ │
│  │ Zaman Offset (s):       [0   ]                     │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  🎨 Tema / Theme                                         │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Tema: [classic ▼]  ☑ Demo Modu (30s)              │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  🎛️ Widget'lar / Widgets                                │
│  ┌────────────────────────────────────────────────────┐ │
│  │ ☑ Yükseklik    ☑ Mesafe      ☑ Kalp               │ │
│  │ ☑ Hız          ☑ Eğim        ☑ Kadans             │ │
│  │ ☑ Güç          ☑ Eğim Graf.  ☑ Harita             │ │
│  │ ☑ İlerleme                                         │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  [▶ Başlat]  [⏸ Duraklat]  [⏹ Durdur]                  │
│                                                          │
│  📊 İlerleme / Progress                                  │
│  ┌────────────────────────────────────────────────────┐ │
│  │ ████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░ 45%    │ │
│  │ ⚙️ Render: 45% | Hız: 28.5 fps                     │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## ✨ Ana Özellikler / Main Features

### 1. 📁 Dosya Yönetimi / File Management

- **Görsel Dosya Seçici / Visual File Picker**
  - Video dosyası seçimi (MP4, MOV, AVI)
  - GPX dosyası seçimi
  - Drag & drop desteği (gelecek sürüm)

### 2. 👤 Kullanıcı Ayarları / User Settings

- **Kişisel Bilgiler / Personal Info**
  - Yaş (kalp atış zonları için)
  - Ağırlık (güç hesabı için)
  - Bisiklet ağırlığı
  
- **Senkronizasyon / Synchronization**
  - Zaman offset ayarı
  - Pozitif/negatif değer desteği
  - Saniye cinsinden hassas ayar

### 3. 🎨 Tema Sistemi / Theme System

- **6 Hazır Tema / 6 Built-in Themes**
  - Classic: Cam efektli klasik
  - Minimal: Sadece yazı
  - Neon: Parlak neon renkler
  - Retro: 80'ler stili
  - Sport: Yarış teması
  - Performance: Hızlı render

- **Canlı Önizleme / Live Preview**
  - Tema değişikliği anında uygulanır
  - Görsel geri bildirim

### 4. 🎛️ Widget Kontrolü / Widget Control

- **10 Widget Seçeneği / 10 Widget Options**
  - ✅/❌ Tek tıkla aç/kapat
  - Gerçek zamanlı güncelleme
  - Performans optimizasyonu

**Widget Listesi:**
- Yükseklik / Altitude
- Mesafe / Distance
- Kalp Atışı / Heart Rate
- Hız / Speed
- Eğim / Gradient
- Kadans / Cadence
- Güç / Power
- Eğim Grafiği / Elevation Profile
- Harita / Route Map
- İlerleme Çubuğu / Progress Bar

### 5. 🎮 Render Kontrolü / Render Control

- **Başlat / Start**
  - Render işlemini başlatır
  - Ayarları doğrular
  - Hata kontrolü yapar

- **Duraklat / Pause**
  - Render'ı geçici durdurur
  - Devam ettirilebilir
  - Kaynak tasarrufu

- **Durdur / Stop**
  - Render'ı iptal eder
  - Kaynakları temizler
  - Güvenli çıkış

### 6. 📊 İlerleme Takibi / Progress Tracking

- **Gerçek Zamanlı Bilgi / Real-time Info**
  - Progress bar (%0-100)
  - Render hızı (fps)
  - Tamamlanma yüzdesi
  - Tahmini kalan süre (gelecek sürüm)

- **Durum Mesajları / Status Messages**
  - Hazır / Ready
  - Render başladı / Rendering
  - Duraklatıldı / Paused
  - Tamamlandı / Completed
  - Hata / Error

### 7. ⚙️ Demo Modu / Demo Mode

- **Hızlı Test / Quick Test**
  - İlk 30 saniye
  - Ayar kontrolü
  - Hızlı önizleme

## 🚀 Performans / Performance

### Optimizasyonlar / Optimizations

1. **Çoklu İş Parçacığı / Multi-threading**
   - Render ayrı thread'de
   - UI donmaz
   - Responsive arayüz

2. **Bellek Yönetimi / Memory Management**
   - Gradient cache
   - Frame buffer
   - Otomatik temizleme

3. **Render Hızı / Render Speed**
   - GPU hızlandırma (OpenCV)
   - Optimize edilmiş algoritmalar
   - Gereksiz hesaplamalar önlenir

### Beklenen Hızlar / Expected Speeds

- **1080p video:** 15-30 fps
- **4K video:** 5-15 fps
- **Demo mode:** 20-40 fps

*Hız donanıma bağlıdır / Speed depends on hardware*

## 🎯 Kullanım Senaryoları / Use Cases

### 1. Hızlı Test / Quick Test
```
1. Video ve GPX seç
2. Demo modu aç
3. Başlat
4. 30 saniye bekle
5. Sonucu kontrol et
```

### 2. Tam Render / Full Render
```
1. Video ve GPX seç
2. Ayarları yapılandır
3. Demo modu kapat
4. Başlat
5. İlerlemeyi izle
```

### 3. Tema Karşılaştırma / Theme Comparison
```
1. Demo modu aç
2. Tema 1 seç → Render
3. Tema 2 seç → Render
4. Sonuçları karşılaştır
```

### 4. Widget Optimizasyonu / Widget Optimization
```
1. Tüm widget'lar açık → Render
2. Hızı not et
3. Gereksiz widget'ları kapat
4. Tekrar render
5. Hız farkını gör
```

## 🔮 Gelecek Özellikler / Future Features

### v2.0 Planları / v2.0 Plans

- [ ] Drag & drop dosya desteği
- [ ] Tema önizleme (thumbnail)
- [ ] Batch processing (çoklu video)
- [ ] Video önizleme (ilk frame)
- [ ] Otomatik zaman offset tespiti
- [ ] Render kuyruğu
- [ ] Profil kaydetme/yükleme
- [ ] Çoklu dil desteği
- [ ] Dark/Light mode
- [ ] Video trimming (kesme)
- [ ] Özel widget konumları
- [ ] Export presets
- [ ] Cloud rendering (opsiyonel)

### v2.1 Planları / v2.1 Plans

- [ ] Video editor entegrasyonu
- [ ] Strava otomatik upload
- [ ] Sosyal medya paylaşım
- [ ] Watermark ekleme
- [ ] Intro/outro desteği
- [ ] Müzik ekleme
- [ ] Ses senkronizasyonu

## 🛠️ Teknik Detaylar / Technical Details

### Kullanılan Teknolojiler / Technologies Used

- **GUI Framework:** PyQt5
- **Video Processing:** OpenCV, MoviePy
- **GPX Parsing:** gpxpy
- **Rendering:** NumPy, cv2
- **Threading:** QThread
- **Packaging:** PyInstaller

### Sistem Gereksinimleri / System Requirements

**Minimum:**
- CPU: 2 cores
- RAM: 4 GB
- Disk: 500 MB
- OS: Windows 7+, Linux (Ubuntu 18.04+)

**Önerilen / Recommended:**
- CPU: 4+ cores
- RAM: 8+ GB
- Disk: 1 GB
- GPU: CUDA destekli (opsiyonel)
- OS: Windows 10+, Linux (Ubuntu 20.04+)

### Dosya Boyutları / File Sizes

- **Executable:** 150-200 MB
- **AppImage:** 160-210 MB
- **Source:** ~5 MB

## 📚 Dokümantasyon / Documentation

- [README.md](README.md) - Genel bilgi
- [BUILD.md](BUILD.md) - Executable oluşturma
- [QUICKSTART.md](QUICKSTART.md) - Hızlı başlangıç
- [GUI_FEATURES.md](GUI_FEATURES.md) - Bu dosya

## 🤝 Katkıda Bulunma / Contributing

GUI geliştirmesine katkıda bulunmak isterseniz:

1. Fork yapın
2. Feature branch oluşturun
3. Değişikliklerinizi yapın
4. Pull request gönderin

**Öncelikli alanlar:**
- UI/UX iyileştirmeleri
- Yeni özellikler
- Bug fixes
- Dokümantasyon
- Çeviriler

---

**Made with ❤️ for the cycling community** 🚴♂️🎥
