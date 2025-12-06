# 🔨 VeloMetrics - Executable Build Guide

Bu rehber VeloMetrics'i standalone executable (exe/AppImage) olarak nasıl derleyeceğinizi gösterir.

This guide shows how to build VeloMetrics as a standalone executable (exe/AppImage).

---

## 📋 Gereksinimler / Requirements

### Windows
- Python 3.8+ (sadece build için / only for building)
- pip

### Linux
- Python 3.8+ (sadece build için / only for building)
- pip
- appimagetool (AppImage için / for AppImage)

---

## 🚀 Hızlı Başlangıç / Quick Start

### 1. Bağımlılıkları Yükle / Install Dependencies

```bash
pip install -r requirements-gui.txt
```

### 2. Executable Oluştur / Build Executable

**Otomatik (Önerilen) / Automatic (Recommended):**
```bash
python build_executable.py
```

**Manuel / Manual:**
```bash
pyinstaller velometrics.spec
```

### 3. Çalıştır / Run

**Windows:**
```bash
dist\VeloMetrics.exe
```

**Linux:**
```bash
./dist/VeloMetrics
```

---

## 📦 AppImage Oluşturma (Linux)

### 1. appimagetool İndir / Download appimagetool

```bash
wget https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
chmod +x appimagetool-x86_64.AppImage
```

### 2. AppDir Yapısı Oluştur / Create AppDir Structure

```bash
mkdir -p VeloMetrics.AppDir/usr/bin
cp dist/VeloMetrics VeloMetrics.AppDir/usr/bin/
cp velometrics.desktop VeloMetrics.AppDir/
cp icon.png VeloMetrics.AppDir/ 2>/dev/null || echo "Icon optional"
```

### 3. AppImage Oluştur / Build AppImage

```bash
./appimagetool-x86_64.AppImage VeloMetrics.AppDir
```

### 4. Çalıştır / Run

```bash
chmod +x VeloMetrics-x86_64.AppImage
./VeloMetrics-x86_64.AppImage
```

---

## 🎯 GUI Kullanımı / GUI Usage

1. **Dosyaları Seç / Select Files:**
   - Video dosyası seç (MP4, MOV, AVI)
   - GPX dosyası seç

2. **Ayarları Yapılandır / Configure Settings:**
   - Yaş, ağırlık, bisiklet ağırlığı
   - Zaman offset (GPS senkronizasyonu)
   - Tema seçimi
   - Widget'ları aç/kapat

3. **Render Başlat / Start Render:**
   - ▶ Başlat butonu
   - ⏸ Duraklat (gerekirse)
   - ⏹ Durdur (iptal için)

4. **İlerlemeyi İzle / Monitor Progress:**
   - Progress bar
   - Render hızı (fps)
   - Tamamlanma yüzdesi

---

## 🔧 Sorun Giderme / Troubleshooting

### "ModuleNotFoundError"
```bash
pip install --upgrade -r requirements-gui.txt
pyinstaller --clean velometrics.spec
```

### Executable çok büyük / Executable too large
```bash
# UPX ile sıkıştır / Compress with UPX
pip install pyinstaller[upx]
pyinstaller --upx-dir=/path/to/upx velometrics.spec
```

### Linux'ta çalışmıyor / Not working on Linux
```bash
# Sistem kütüphanelerini kontrol et / Check system libraries
ldd dist/VeloMetrics
sudo apt-get install libxcb-xinerama0 libxkbcommon-x11-0
```

### Windows'ta antivirus uyarısı / Antivirus warning on Windows
- Normal bir durum (PyInstaller executable'ları bazen false positive verir)
- Güvenli liste'ye ekleyin veya dijital imza ekleyin

---

## 📊 Build Boyutları / Build Sizes

- **Windows EXE:** ~150-200 MB
- **Linux Binary:** ~150-200 MB
- **AppImage:** ~160-210 MB

Boyut büyük çünkü tüm Python runtime + OpenCV + MoviePy dahil.

Size is large because it includes full Python runtime + OpenCV + MoviePy.

---

## 🎨 Özelleştirme / Customization

### İkon Değiştir / Change Icon

**Windows:**
```bash
pyinstaller --icon=your_icon.ico velometrics.spec
```

**Linux:**
```bash
cp your_icon.png VeloMetrics.AppDir/velometrics.png
```

### Uygulama Adı / Application Name

`velometrics.spec` dosyasında:
```python
name='YourAppName'
```

---

## 📝 Notlar / Notes

- Executable ilk çalıştırmada yavaş başlayabilir (normal)
- Tüm bağımlılıklar dahil, Python kurulumu gerekmez
- Portable - USB'den çalıştırılabilir
- Otomatik güncellemeler yok (manuel güncelleme gerekli)

---

## 🔗 Kaynaklar / Resources

- PyInstaller: https://pyinstaller.org/
- AppImage: https://appimage.org/
- VeloMetrics: https://github.com/kocercan/VeloMetrics

---

**Made with ❤️ for the cycling community** 🚴♂️
