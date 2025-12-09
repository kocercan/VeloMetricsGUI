# ================================================================
#  OTOMATIK ZAMAN SENKRONİZASYONU (time_sync.py)
#  AUTOMATIC TIME SYNCHRONIZATION
# ================================================================
#  Video metadata ve GPX timestamp'lerini karşılaştırarak
#  otomatik zaman offset hesaplar
# ================================================================

from datetime import datetime, timedelta
import subprocess
import json
import os


def get_video_start_time(video_path):
    """
    Video'nun gerçek başlangıç zamanını hesapla.
    Video metadata'sı dosyanın kapatıldığı zamanı gösterir.
    Başlangıç zamanı = Kapatılma zamanı - Video süresi
    
    Args:
        video_path (str): Video dosyasının yolu
    
    Returns:
        tuple: (başlangıç_zamanı, video_süresi) veya (None, None)
    """
    try:
        # ffprobe ile metadata ve süre oku
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode != 0:
            print(f"⚠️  ffprobe error: {result.stderr}")
            return None, None
        
        metadata = json.loads(result.stdout)
        
        # Video süresini al
        duration = None
        try:
            duration = float(metadata['format']['duration'])
        except (KeyError, ValueError, TypeError):
            print("⚠️  Video süresi bulunamadı")
            return None, None
        
        # Kapatılma zamanını al
        time_fields = [
            ('format', 'tags', 'creation_time'),
            ('format', 'tags', 'date'),
            ('streams', 0, 'tags', 'creation_time'),
            ('streams', 0, 'tags', 'date'),
        ]
        
        end_time = None
        for fields in time_fields:
            try:
                data = metadata
                for field in fields:
                    data = data[field]
                
                # ISO 8601 formatını parse et
                time_str = data.replace('Z', '+00:00')
                end_time = datetime.fromisoformat(time_str)
                break
            except (KeyError, IndexError, ValueError, TypeError):
                continue
        
        if not end_time:
            print("⚠️  Video metadata'da zaman bilgisi bulunamadı")
            return None, None
        
        # Timezone aware ise naive'e çevir
        if end_time.tzinfo:
            end_time = end_time.replace(tzinfo=None)
        
        # Başlangıç zamanını hesapla
        start_time = end_time - timedelta(seconds=duration)
        
        print(f"✅ Video end time: {end_time}")
        print(f"✅ Video duration: {duration:.1f}s ({duration/60:.1f} min)")
        print(f"✅ Video start time: {start_time}")
        
        return start_time, duration
        
    except FileNotFoundError:
        print("❌ ffprobe bulunamadı. Lütfen ffmpeg yükleyin.")
        return None, None
    except subprocess.TimeoutExpired:
        print("❌ ffprobe timeout")
        return None, None
    except Exception as e:
        print(f"❌ Video metadata okuma hatası: {e}")
        return None, None


def get_gpx_start_time(gpx_points):
    """
    GPX dosyasının başlangıç zamanını al.
    
    Args:
        gpx_points (list): parse_gpx() fonksiyonundan dönen waypoint listesi
    
    Returns:
        datetime: GPX başlangıç zamanı veya None
    """
    if not gpx_points:
        return None
    
    first_point = gpx_points[0]
    gpx_time = first_point.get('t')
    
    if gpx_time:
        print(f"✅ GPX start time: {gpx_time}")
    else:
        print("⚠️  GPX'te zaman bilgisi yok")
    
    return gpx_time


def calculate_auto_offset(video_path, gpx_points):
    """
    Video ve GPX arasındaki zaman farkını otomatik hesapla.
    
    Video metadata'sı dosyanın kapatıldığı zamanı gösterir.
    Başlangıç zamanı = Kapatılma zamanı - Video süresi
    Offset = Video başlangıcı - GPX başlangıcı
    
    Args:
        video_path (str): Video dosyasının yolu
        gpx_points (list): GPX waypoint listesi
    
    Returns:
        int: Zaman offset (saniye) veya None
    """
    video_start, video_duration = get_video_start_time(video_path)
    gpx_time = get_gpx_start_time(gpx_points)
    
    if not video_start or not gpx_time:
        print("❌ Otomatik senkronizasyon başarısız - metadata eksik")
        return None
    
    # Timezone aware ise naive'e çevir
    if gpx_time.tzinfo:
        gpx_time = gpx_time.replace(tzinfo=None)
    
    # Offset hesapla: GPX başlangıcından video başlangıcına kadar geçen süre
    offset = (video_start - gpx_time).total_seconds()
    
    print(f"\n⏱️  Zaman Farkı Analizi:")
    print(f"   GPX başlangıç:   {gpx_time}")
    print(f"   Video başlangıç: {video_start}")
    print(f"   Offset:          {offset:.0f} saniye ({offset/60:.1f} dakika)")
    
    if offset > 0:
        print(f"   ➡️  GPX, videodan {offset:.0f}s ({offset/60:.1f}dk) ÖNCE başladı")
    elif offset < 0:
        print(f"   ➡️  GPX, videodan {abs(offset):.0f}s ({abs(offset)/60:.1f}dk) SONRA başladı")
    else:
        print(f"   ✅ Video ve GPX aynı anda başladı")
    
    return int(offset)


def validate_sync(video_path, gpx_points, manual_offset=0):
    """
    Manuel offset ile otomatik offset'i karşılaştır.
    
    Args:
        video_path (str): Video dosyasının yolu
        gpx_points (list): GPX waypoint listesi
        manual_offset (int): Manuel girilen offset (saniye)
    
    Returns:
        dict: Karşılaştırma sonuçları
    """
    auto_offset = calculate_auto_offset(video_path, gpx_points)
    
    if auto_offset is None:
        return {
            'auto_available': False,
            'manual_offset': manual_offset,
            'auto_offset': None,
            'difference': None,
            'recommendation': 'use_manual'
        }
    
    difference = abs(auto_offset - manual_offset)
    
    result = {
        'auto_available': True,
        'manual_offset': manual_offset,
        'auto_offset': auto_offset,
        'difference': difference,
    }
    
    # Öneri ver
    if difference < 5:
        result['recommendation'] = 'both_ok'
        print(f"\n✅ Manuel ve otomatik offset uyumlu (fark: {difference}s)")
    elif difference < 30:
        result['recommendation'] = 'check_manual'
        print(f"\n⚠️  Manuel ve otomatik offset arasında fark var (fark: {difference}s)")
        print(f"   Otomatik offset kullanmanız önerilir: {auto_offset}s")
    else:
        result['recommendation'] = 'use_auto'
        print(f"\n❌ Manuel offset yanlış olabilir (fark: {difference}s)")
        print(f"   Otomatik offset kullanın: {auto_offset}s")
    
    return result


if __name__ == "__main__":
    print("✅ Time synchronization module loaded")
    print("   • get_video_creation_time(video_path)")
    print("   • get_gpx_start_time(gpx_points)")
    print("   • calculate_auto_offset(video_path, gpx_points)")
    print("   • validate_sync(video_path, gpx_points, manual_offset)")
