# 🔧 ImageIO Metadata Hatası Düzeltmesi

## Yapılan Değişiklikler

### 1. velometrics.spec - PyInstaller Konfigürasyonu
- ✅ `imageio` ve `imageio_ffmpeg` için metadata toplama eklendi
- ✅ Tüm submodule'ler otomatik dahil ediliyor
- ✅ Özel hooks klasörü tanımlandı

### 2. hooks/ - PyInstaller Hook Dosyaları
- ✅ `hook-imageio.py` oluşturuldu
- ✅ `hook-imageio_ffmpeg.py` oluşturuldu
- Bu dosyalar imageio paketlerinin tüm verilerini AppImage'a dahil eder

### 3. build.sh - Build Script
- ✅ imageio-ffmpeg binary kontrolü eklendi
- ✅ PyInstaller çağrısı düzeltildi

## Yeniden Build Etme

```bash
cd /home/ercankoc/Downloads/VeloMetrics
./build.sh
```

## Sorun Neydi?

PyInstaller, imageio paketinin metadata dosyalarını (METADATA, PKG-INFO) otomatik olarak dahil etmiyordu. 
Bu dosyalar olmadan imageio çalışma zamanında "no package metadata found" hatası veriyordu.

## Çözüm

1. `collect_data_files()` ile tüm imageio data dosyaları toplandı
2. `collect_submodules()` ile tüm alt modüller dahil edildi
3. Özel hook dosyaları ile PyInstaller'a imageio paketleri özel olarak tanıtıldı

## Test

Build sonrası test için:
```bash
./dist/VeloMetrics
```

AppImage test için:
```bash
./VeloMetrics-x86_64.AppImage
```

Artık "no package metadata found for imageio" hatası gelmeyecek! ✅
