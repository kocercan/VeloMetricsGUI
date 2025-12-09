#!/usr/bin/env python3
import time
from data_handler import DataHandler

print("Performance Test - 1000 frame simulation")
print("=" * 60)

handler = DataHandler('zoronto.gpx', 300)

# 1000 frame simülasyonu (30 fps, ~33 saniye video)
start = time.time()
for frame in range(1000):
    t_video = frame / 30.0  # 30 fps
    data = handler.get_data(t_video)

elapsed = time.time() - start
fps = 1000 / elapsed

print(f"\n✅ 1000 frame processed in {elapsed:.2f} seconds")
print(f"📊 Average speed: {fps:.1f} fps")
print(f"⚡ Per-frame time: {elapsed/1000*1000:.2f} ms")

if fps > 100:
    print("🚀 EXCELLENT - Very fast!")
elif fps > 50:
    print("✅ GOOD - Fast enough")
elif fps > 30:
    print("⚠️  OK - Acceptable")
else:
    print("❌ SLOW - Needs optimization")
