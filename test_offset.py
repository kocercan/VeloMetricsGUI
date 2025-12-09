#!/usr/bin/env python3
import sys
from datetime import timedelta
from data_handler import DataHandler
import config

# Test için offset ayarla
config.ZAMAN_OFFSET_SANIYE = 300  # +5 dakika

print("=" * 60)
print("TIME OFFSET TEST")
print("=" * 60)

# GPX yükle
handler = DataHandler('zoronto.gpx', config.ZAMAN_OFFSET_SANIYE)

print(f"\nGPX Start Time: {handler.gpx_start}")
print(f"Time Offset: {config.ZAMAN_OFFSET_SANIYE} seconds")
print(f"First Point Time: {handler.points[0]['t']}")
print(f"Second Point Time: {handler.points[1]['t']}")

# Video zamanları test et
test_times = [0, 10, 30, 60, 120, 300]

print("\n" + "=" * 60)
print("VIDEO TIME → TARGET TIME → DATA")
print("=" * 60)

for t_video in test_times:
    target_time = handler.gpx_start + timedelta(seconds=t_video + config.ZAMAN_OFFSET_SANIYE)
    data = handler.get_data(t_video)
    
    print(f"\nVideo: {t_video}s")
    print(f"  Target Time: {target_time}")
    print(f"  Speed: {data.get('speed', 0):.1f} km/h")
    print(f"  HR: {data.get('hr', 'N/A')}")
    print(f"  Distance: {data.get('cum_dist', 0):.1f} m")
    print(f"  Index: {data.get('idx', 0)}")
    
    # Karşılaştırma
    if target_time <= handler.points[0]['t']:
        print(f"  ⚠️  BEFORE START (target <= first point)")
    elif target_time >= handler.points[-1]['t']:
        print(f"  ⚠️  AFTER END (target >= last point)")
    else:
        print(f"  ✅ IN RANGE")

print("\n" + "=" * 60)
