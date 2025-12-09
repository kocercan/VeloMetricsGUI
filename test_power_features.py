#!/usr/bin/env python3
"""
Test script for power features
"""

import sys

def test_power_zones():
    """Test power zone calculation"""
    print("🧪 Testing Power Zones...")
    
    from config import calculate_power_zones
    
    # Test with FTP = 250W
    ftp = 250
    zones = calculate_power_zones(ftp)
    
    if zones:
        print(f"✅ Power zones calculated for FTP={ftp}W:")
        for zone_num, zone_info in zones.items():
            print(f"   Zone {zone_num}: {zone_info['min']}-{zone_info['max']}W - {zone_info['desc']}")
    else:
        print("❌ Power zones calculation failed")
        return False
    
    # Test with no FTP
    zones_none = calculate_power_zones(None)
    if zones_none is None:
        print("✅ Correctly returns None when FTP is not set")
    else:
        print("❌ Should return None when FTP is not set")
        return False
    
    return True

def test_get_power_zone():
    """Test power zone detection"""
    print("\n🧪 Testing Power Zone Detection...")
    
    from data_handler import get_power_zone
    from config import USER_FTP, calculate_power_zones, POWER_ZONES
    
    # Set test FTP
    import config
    config.USER_FTP = 250
    config.POWER_ZONES = calculate_power_zones(250)
    
    test_cases = [
        (100, 1, "Zone 1 - Recovery"),
        (150, 2, "Zone 2 - Endurance"),
        (200, 3, "Zone 3 - Tempo"),
        (240, 4, "Zone 4 - Threshold"),
        (280, 5, "Zone 5 - VO2 Max"),
        (320, 6, "Zone 6 - Anaerobic"),
    ]
    
    for power, expected_zone, desc in test_cases:
        zone_num, zone_color, zone_text, ftp_percent = get_power_zone(power)
        if zone_num == expected_zone:
            print(f"✅ {power}W -> {zone_text} ({ftp_percent}% FTP)")
        else:
            print(f"❌ {power}W -> Expected Zone {expected_zone}, got Zone {zone_num}")
            return False
    
    return True

def test_gpx_power_parsing():
    """Test GPX power data parsing"""
    print("\n🧪 Testing GPX Power Parsing...")
    
    # Create a test GPX file with power data
    test_gpx = """<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1">
  <trk>
    <trkseg>
      <trkpt lat="41.0082" lon="28.9784">
        <ele>100</ele>
        <time>2024-01-01T10:00:00Z</time>
        <extensions>
          <power>250</power>
        </extensions>
      </trkpt>
      <trkpt lat="41.0083" lon="28.9785">
        <ele>101</ele>
        <time>2024-01-01T10:00:01Z</time>
        <extensions>
          <power>260</power>
        </extensions>
      </trkpt>
    </trkseg>
  </trk>
</gpx>"""
    
    # Write test file
    with open('test_power.gpx', 'w') as f:
        f.write(test_gpx)
    
    try:
        from data_handler import parse_gpx
        points = parse_gpx('test_power.gpx')
        
        if points and len(points) == 2:
            if points[0].get('power') == 250 and points[1].get('power') == 260:
                print("✅ GPX power data parsed correctly")
                print(f"   Point 1: {points[0]['power']}W")
                print(f"   Point 2: {points[1]['power']}W")
                return True
            else:
                print(f"❌ Power values incorrect: {points[0].get('power')}, {points[1].get('power')}")
                return False
        else:
            print(f"❌ Failed to parse GPX: {len(points) if points else 0} points")
            return False
    finally:
        import os
        if os.path.exists('test_power.gpx'):
            os.remove('test_power.gpx')

def test_power_config():
    """Test power configuration"""
    print("\n🧪 Testing Power Configuration...")
    
    from config import POWER_CONFIG, USER_FTP, POWER_ZONES
    
    required_keys = ['use_gpx_power', 'avg_window_3s', 'avg_window_10s', 'avg_window_30s']
    
    for key in required_keys:
        if key in POWER_CONFIG:
            print(f"✅ {key}: {POWER_CONFIG[key]}")
        else:
            print(f"❌ Missing config key: {key}")
            return False
    
    print(f"✅ USER_FTP: {USER_FTP}")
    print(f"✅ POWER_ZONES: {'Configured' if POWER_ZONES else 'Not configured (FTP not set)'}")
    
    return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("⚡ VeloMetrics Power Features Test Suite")
    print("=" * 60)
    
    tests = [
        ("Power Zones Calculation", test_power_zones),
        ("Power Zone Detection", test_get_power_zone),
        ("GPX Power Parsing", test_gpx_power_parsing),
        ("Power Configuration", test_power_config),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("📊 Test Results:")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("=" * 60)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
