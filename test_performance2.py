#!/usr/bin/env python3
import time
from data_handler import DataHandler

print("Performance Test - Starting from different times")
print("=" * 60)

handler = DataHandler('zoronto.gpx', 300)

# Test 1: Start from 0
print("\n📍 Test 1: Start from t=0")
start = time.time()
for frame in range(500):
    t_video = frame / 30.0
    data = handler.get_data(t_video)
elapsed1 = time.time() - start
print(f"   500 frames: {elapsed1:.3f}s ({500/elapsed1:.0f} fps)")

# Test 2: Start from 300s (5 minutes)
print("\n📍 Test 2: Start from t=300s")
handler.last_idx = 0  # Reset cache
start = time.time()
for frame in range(500):
    t_video = 300 + (frame / 30.0)
    data = handler.get_data(t_video)
elapsed2 = time.time() - start
print(f"   500 frames: {elapsed2:.3f}s ({500/elapsed2:.0f} fps)")

# Test 3: Start from 600s (10 minutes)
print("\n📍 Test 3: Start from t=600s")
handler.last_idx = 0  # Reset cache
start = time.time()
for frame in range(500):
    t_video = 600 + (frame / 30.0)
    data = handler.get_data(t_video)
elapsed3 = time.time() - start
print(f"   500 frames: {elapsed3:.3f}s ({500/elapsed3:.0f} fps)")

print("\n" + "=" * 60)
if elapsed2 > elapsed1 * 2 or elapsed3 > elapsed1 * 2:
    print("⚠️  Performance degrades with start time!")
else:
    print("✅ Performance consistent across start times")
