"""
Test script to verify micro event detection system is working correctly.
Run this to check your installation and basic functionality.
"""

import sys
import numpy as np
import pandas as pd

def test_imports():
    """Test that all required libraries can be imported."""
    print("Testing imports...")
    try:
        import numpy as np
        import pandas as pd
        import scipy
        import matplotlib.pyplot as plt
        from data_generator import SyntheticIMUGenerator
        from event_detector import MicroEventDetector
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        print("  Please install requirements: pip install -r requirements.txt")
        return False

def test_data_generation():
    """Test synthetic data generation."""
    print("\nTesting data generation...")
    try:
        from data_generator import SyntheticIMUGenerator
        
        generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=10)
        data = generator.generate_baseline_motion()
        
        # Check data shape
        assert len(data) == 500, f"Expected 500 samples, got {len(data)}"
        
        # Check columns
        required_cols = ['timestamp_ns', 'ax', 'ay', 'az', 'gx', 'gy', 'gz']
        for col in required_cols:
            assert col in data.columns, f"Missing column: {col}"
        
        # Check data types
        assert data['timestamp_ns'].dtype == np.int64, "timestamp_ns should be int64"
        
        # Check gravity in az
        mean_az = np.mean(data['az'])
        assert 9.0 < mean_az < 10.5, f"Expected az ~9.81, got {mean_az:.2f}"
        
        print("✓ Data generation working correctly")
        return True
    except Exception as e:
        print(f"✗ Data generation failed: {e}")
        return False

def test_event_injection():
    """Test event injection."""
    print("\nTesting event injection...")
    try:
        from data_generator import SyntheticIMUGenerator
        
        generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=10)
        data = generator.generate_baseline_motion()
        
        # Test each event type
        event_types = [
            ('MICRO_BRAKE', 2.0, 0.7),
            ('MICRO_ACCELERATION', 4.0, 0.6),
            ('POTHOLE_IMPACT', 6.0, 0.8),
            ('ROAD_VIBRATION_BURST', 8.0, 0.65),
            ('LATERAL_WOBBLE', 9.0, 0.55),
        ]
        
        for event_type, timestamp, severity in event_types:
            data_copy = data.copy()
            if event_type == 'MICRO_BRAKE':
                data_copy, event = generator.inject_micro_brake(data_copy, timestamp, severity)
            elif event_type == 'MICRO_ACCELERATION':
                data_copy, event = generator.inject_micro_acceleration(data_copy, timestamp, severity)
            elif event_type == 'POTHOLE_IMPACT':
                data_copy, event = generator.inject_pothole_impact(data_copy, timestamp, severity)
            elif event_type == 'ROAD_VIBRATION_BURST':
                data_copy, event = generator.inject_road_vibration_burst(data_copy, timestamp, severity)
            elif event_type == 'LATERAL_WOBBLE':
                data_copy, event = generator.inject_lateral_wobble(data_copy, timestamp, severity)
            
            assert event is not None, f"Failed to inject {event_type}"
            assert event['event_type'] == event_type
            assert abs(event['timestamp'] - timestamp) < 0.1
            assert abs(event['severity'] - severity) < 0.01
        
        print("✓ Event injection working correctly")
        return True
    except Exception as e:
        print(f"✗ Event injection failed: {e}")
        return False

def test_detector_initialization():
    """Test detector initialization."""
    print("\nTesting detector initialization...")
    try:
        from event_detector import MicroEventDetector
        
        detector = MicroEventDetector(sampling_rate=50)
        
        assert detector.sampling_rate == 50
        assert abs(detector.dt - 0.02) < 0.001
        assert hasattr(detector, 'lpf_b')
        assert hasattr(detector, 'hpf_b')
        
        print("✓ Detector initialization working correctly")
        return True
    except Exception as e:
        print(f"✗ Detector initialization failed: {e}")
        return False

def test_signal_preprocessing():
    """Test signal preprocessing."""
    print("\nTesting signal preprocessing...")
    try:
        from event_detector import MicroEventDetector
        
        detector = MicroEventDetector(sampling_rate=50)
        
        # Create test signal
        t = np.linspace(0, 10, 500)
        signal_test = np.sin(2 * np.pi * 5 * t) + 0.1 * np.random.randn(500)
        
        # Test lowpass
        filtered = detector.preprocess_signal(signal_test, 'lowpass')
        assert len(filtered) == len(signal_test)
        assert np.std(filtered) < np.std(signal_test)  # Should reduce noise
        
        # Test highpass
        signal_with_dc = signal_test + 5.0
        filtered = detector.preprocess_signal(signal_with_dc, 'highpass')
        assert abs(np.mean(filtered)) < 1.0  # Should remove DC
        
        print("✓ Signal preprocessing working correctly")
        return True
    except Exception as e:
        print(f"✗ Signal preprocessing failed: {e}")
        return False

def test_detection():
    """Test event detection."""
    print("\nTesting event detection...")
    try:
        from data_generator import SyntheticIMUGenerator
        from event_detector import MicroEventDetector
        
        # Generate data with known events
        generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=20)
        event_schedule = [
            ('MICRO_BRAKE', 5.0, 0.7),
            ('POTHOLE_IMPACT', 10.0, 0.8),
            ('LATERAL_WOBBLE', 15.0, 0.6),
        ]
        data, ground_truth = generator.generate_data_with_events(event_schedule)
        
        # Detect events
        detector = MicroEventDetector(sampling_rate=50)
        detected = detector.detect_all_events(data)
        
        assert len(detected) > 0, "No events detected"
        
        # Check event structure
        for event in detected:
            assert 'event_type' in event
            assert 'timestamp' in event
            assert 'duration_ms' in event
            assert 'severity' in event
            assert 'segment_id' in event
            assert 0.0 <= event['severity'] <= 1.0
            assert event['duration_ms'] > 0
        
        print(f"✓ Event detection working correctly (detected {len(detected)} events)")
        return True
    except Exception as e:
        print(f"✗ Event detection failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_json_output():
    """Test JSON output format."""
    print("\nTesting JSON output...")
    try:
        import json
        from data_generator import SyntheticIMUGenerator
        from event_detector import MicroEventDetector
        
        # Generate and detect
        generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=10)
        data = generator.generate_baseline_motion()
        data, event = generator.inject_micro_brake(data, 5.0, 0.7)
        
        detector = MicroEventDetector(sampling_rate=50)
        detected = detector.detect_all_events(data)
        
        # Try to serialize to JSON
        json_str = json.dumps(detected)
        
        # Try to deserialize
        parsed = json.loads(json_str)
        
        assert len(parsed) > 0
        assert isinstance(parsed, list)
        
        print("✓ JSON output working correctly")
        return True
    except Exception as e:
        print(f"✗ JSON output failed: {e}")
        return False

def run_all_tests():
    """Run all tests and report results."""
    print("=" * 70)
    print("MICRO EVENT DETECTION - SYSTEM TEST")
    print("=" * 70)
    print()
    
    tests = [
        ("Imports", test_imports),
        ("Data Generation", test_data_generation),
        ("Event Injection", test_event_injection),
        ("Detector Initialization", test_detector_initialization),
        ("Signal Preprocessing", test_signal_preprocessing),
        ("Event Detection", test_detection),
        ("JSON Output", test_json_output),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"✗ {name} crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print()
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8s} {name}")
    
    print()
    print(f"Passed: {passed}/{total} ({100*passed/total:.0f}%)")
    print()
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        print()
        print("Next steps:")
        print("  1. Run: python quick_start.py")
        print("  2. Open: micro_event_detection.ipynb")
        print("  3. Read: README.md")
        return 0
    else:
        print("⚠️  Some tests failed. Please check error messages above.")
        print()
        print("Common issues:")
        print("  - Missing dependencies: pip install -r requirements.txt")
        print("  - Wrong Python version: requires Python 3.7+")
        print("  - Import errors: check file paths and PYTHONPATH")
        return 1

if __name__ == '__main__':
    exit_code = run_all_tests()
    sys.exit(exit_code)
