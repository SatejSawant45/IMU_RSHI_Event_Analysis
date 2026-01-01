#!/usr/bin/env python3
"""
Example Usage Scripts - Micro Event Detection
Demonstrates various ways to use the detection system
"""

import numpy as np
import pandas as pd
import json
from data_generator import SyntheticIMUGenerator
from event_detector import MicroEventDetector


# ============================================================================
# EXAMPLE 1: Basic Detection with Default Settings
# ============================================================================

def example_1_basic_detection():
    """Most basic usage - generate data and detect events."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Detection")
    print("="*60)
    
    # Generate synthetic data
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=30)
    events_to_inject = [
        ('MICRO_BRAKE', 5.0, 0.7),
        ('POTHOLE_IMPACT', 15.0, 0.8),
        ('LATERAL_WOBBLE', 20.0, 0.6),
    ]
    data, ground_truth = generator.generate_data_with_events(events_to_inject)
    
    # Detect events
    detector = MicroEventDetector(sampling_rate=50)
    detected = detector.detect_all_events(data)
    
    print(f"Detected {len(detected)} events from {len(data)} samples")
    for event in detected:
        print(f"  {event['event_type']:25s} at {event['timestamp']:6.2f}s, "
              f"severity={event['severity']:.2f}")


# ============================================================================
# EXAMPLE 2: Detect Specific Event Type Only
# ============================================================================

def example_2_specific_event():
    """Detect only one type of event."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Detect Only Potholes")
    print("="*60)
    
    # Generate data
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=20)
    events_to_inject = [
        ('POTHOLE_IMPACT', 5.0, 0.6),
        ('POTHOLE_IMPACT', 10.0, 0.9),
        ('POTHOLE_IMPACT', 15.0, 0.5),
        ('MICRO_BRAKE', 12.0, 0.7),  # This won't be in results
    ]
    data, _ = generator.generate_data_with_events(events_to_inject)
    
    # Detect only potholes
    detector = MicroEventDetector(sampling_rate=50)
    potholes = detector.detect_pothole_impact(data)
    
    print(f"Found {len(potholes)} pothole impacts:")
    for pothole in potholes:
        print(f"  Time: {pothole['timestamp']:6.2f}s, "
              f"Duration: {pothole['duration_ms']:5.1f}ms, "
              f"Severity: {pothole['severity']:.3f}")


# ============================================================================
# EXAMPLE 3: Process Real CSV File
# ============================================================================

def example_3_process_csv():
    """Load and process a CSV file."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Process CSV File")
    print("="*60)
    
    # First create a sample CSV file
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=15)
    events_to_inject = [
        ('MICRO_BRAKE', 3.0, 0.65),
        ('POTHOLE_IMPACT', 8.0, 0.75),
    ]
    data, ground_truth = generator.generate_data_with_events(events_to_inject)
    data.to_csv('example_data.csv', index=False)
    print("Created example_data.csv")
    
    # Load and process
    imu_data = pd.read_csv('example_data.csv')
    detector = MicroEventDetector(sampling_rate=50)
    events = detector.detect_all_events(imu_data)
    
    # Save results
    detector.save_events(events, 'example_results.json')
    print(f"Processed {len(imu_data)} samples")
    print(f"Detected {len(events)} events")
    print("Results saved to example_results.json")


# ============================================================================
# EXAMPLE 4: Custom Event Injection with High Severity
# ============================================================================

def example_4_custom_severity():
    """Create events with varying severity levels."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Custom Severity Levels")
    print("="*60)
    
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=25)
    
    # Create events with different severity
    events_to_inject = [
        ('MICRO_BRAKE', 3.0, 0.3),   # Low severity
        ('MICRO_BRAKE', 8.0, 0.6),   # Medium severity
        ('MICRO_BRAKE', 13.0, 0.9),  # High severity
        ('POTHOLE_IMPACT', 18.0, 0.4),  # Low severity
        ('POTHOLE_IMPACT', 22.0, 0.95), # Very high severity
    ]
    
    data, ground_truth = generator.generate_data_with_events(events_to_inject)
    detector = MicroEventDetector(sampling_rate=50)
    detected = detector.detect_all_events(data)
    
    print("Severity levels:")
    for gt, det in zip(ground_truth, detected):
        print(f"  {gt['event_type']:25s} - "
              f"Injected: {gt['severity']:.2f}, "
              f"Detected: {det['severity']:.2f}")


# ============================================================================
# EXAMPLE 5: Batch Processing Multiple Files
# ============================================================================

def example_5_batch_processing():
    """Process multiple data files in batch."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Batch Processing")
    print("="*60)
    
    # Generate multiple files
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=10)
    
    files_to_process = []
    for i in range(3):
        filename = f'batch_data_{i+1}.csv'
        events = [
            ('MICRO_BRAKE', 3.0, 0.6),
            ('POTHOLE_IMPACT', 7.0, 0.7),
        ]
        data, _ = generator.generate_data_with_events(events)
        data.to_csv(filename, index=False)
        files_to_process.append(filename)
        print(f"Created {filename}")
    
    # Process all files
    detector = MicroEventDetector(sampling_rate=50)
    all_results = {}
    
    for filename in files_to_process:
        data = pd.read_csv(filename)
        events = detector.detect_all_events(data)
        all_results[filename] = events
        print(f"  {filename}: {len(events)} events detected")
    
    # Save combined results
    with open('batch_results.json', 'w') as f:
        json.dump(all_results, f, indent=2)
    print("Combined results saved to batch_results.json")


# ============================================================================
# EXAMPLE 6: Real-time Simulation (Streaming Processing)
# ============================================================================

def example_6_streaming():
    """Simulate real-time streaming data processing."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Streaming Processing Simulation")
    print("="*60)
    
    # Generate full dataset
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=30)
    events_to_inject = [
        ('MICRO_BRAKE', 5.0, 0.7),
        ('POTHOLE_IMPACT', 15.0, 0.8),
        ('LATERAL_WOBBLE', 25.0, 0.6),
    ]
    full_data, _ = generator.generate_data_with_events(events_to_inject)
    
    # Process in chunks (simulating streaming)
    detector = MicroEventDetector(sampling_rate=50)
    chunk_duration = 5  # seconds
    chunk_size = chunk_duration * 50  # samples
    
    all_events = []
    for i in range(0, len(full_data), chunk_size):
        chunk = full_data.iloc[i:i+chunk_size]
        if len(chunk) < 100:  # Skip very small chunks
            continue
        
        events = detector.detect_all_events(chunk)
        all_events.extend(events)
        
        start_time = chunk.iloc[0]['timestamp_ns'] / 1e9
        end_time = chunk.iloc[-1]['timestamp_ns'] / 1e9
        print(f"  Processed chunk {start_time:.1f}s - {end_time:.1f}s: "
              f"{len(events)} events")
    
    print(f"Total events detected: {len(all_events)}")


# ============================================================================
# EXAMPLE 7: Filter Events by Severity
# ============================================================================

def example_7_severity_filtering():
    """Filter detected events by severity threshold."""
    print("\n" + "="*60)
    print("EXAMPLE 7: Severity-based Filtering")
    print("="*60)
    
    # Generate data with varied severity
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=20)
    events_to_inject = [
        ('MICRO_BRAKE', 3.0, 0.4),
        ('MICRO_BRAKE', 6.0, 0.7),
        ('MICRO_BRAKE', 9.0, 0.9),
        ('POTHOLE_IMPACT', 12.0, 0.5),
        ('POTHOLE_IMPACT', 15.0, 0.85),
    ]
    data, _ = generator.generate_data_with_events(events_to_inject)
    
    detector = MicroEventDetector(sampling_rate=50)
    all_events = detector.detect_all_events(data)
    
    # Filter by severity levels
    low_severity = [e for e in all_events if e['severity'] < 0.5]
    medium_severity = [e for e in all_events if 0.5 <= e['severity'] < 0.7]
    high_severity = [e for e in all_events if e['severity'] >= 0.7]
    
    print(f"Total events: {len(all_events)}")
    print(f"  Low severity (< 0.5): {len(low_severity)}")
    print(f"  Medium severity (0.5-0.7): {len(medium_severity)}")
    print(f"  High severity (≥ 0.7): {len(high_severity)}")
    
    print("\nHigh severity events only:")
    for event in high_severity:
        print(f"  {event['event_type']:25s} at {event['timestamp']:6.2f}s, "
              f"severity={event['severity']:.3f}")


# ============================================================================
# EXAMPLE 8: Compare Detection with Ground Truth
# ============================================================================

def example_8_ground_truth_comparison():
    """Compare detected events with known ground truth."""
    print("\n" + "="*60)
    print("EXAMPLE 8: Ground Truth Comparison")
    print("="*60)
    
    # Generate data with known events
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=20)
    events_to_inject = [
        ('MICRO_BRAKE', 4.0, 0.7),
        ('POTHOLE_IMPACT', 10.0, 0.8),
        ('LATERAL_WOBBLE', 16.0, 0.6),
    ]
    data, ground_truth = generator.generate_data_with_events(events_to_inject)
    
    # Detect events
    detector = MicroEventDetector(sampling_rate=50)
    detected = detector.detect_all_events(data)
    
    # Compare
    print(f"Ground Truth: {len(ground_truth)} events")
    print(f"Detected: {len(detected)} events")
    print()
    
    tolerance = 0.5  # seconds
    matched = 0
    
    for gt_event in ground_truth:
        gt_time = gt_event['timestamp']
        gt_type = gt_event['event_type']
        
        # Find matching detection
        match_found = False
        for det_event in detected:
            if (det_event['event_type'] == gt_type and 
                abs(det_event['timestamp'] - gt_time) < tolerance):
                match_found = True
                time_error = det_event['timestamp'] - gt_time
                severity_error = det_event['severity'] - gt_event['severity']
                print(f"✓ {gt_type:25s}")
                print(f"    Time: GT={gt_time:.2f}s, Det={det_event['timestamp']:.2f}s "
                      f"(Δ={time_error:+.3f}s)")
                print(f"    Severity: GT={gt_event['severity']:.2f}, "
                      f"Det={det_event['severity']:.2f} "
                      f"(Δ={severity_error:+.3f})")
                matched += 1
                break
        
        if not match_found:
            print(f"✗ {gt_type:25s} at {gt_time:.2f}s - NOT DETECTED")
    
    print(f"\nMatched: {matched}/{len(ground_truth)} "
          f"({100*matched/len(ground_truth):.0f}%)")


# ============================================================================
# EXAMPLE 9: Export for Visualization
# ============================================================================

def example_9_export_for_viz():
    """Generate data and events for external visualization."""
    print("\n" + "="*60)
    print("EXAMPLE 9: Export for Visualization")
    print("="*60)
    
    # Generate comprehensive dataset
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=30)
    events_to_inject = [
        ('MICRO_BRAKE', 3.0, 0.6),
        ('MICRO_ACCELERATION', 7.0, 0.55),
        ('POTHOLE_IMPACT', 11.0, 0.8),
        ('ROAD_VIBRATION_BURST', 16.0, 0.7),
        ('LATERAL_WOBBLE', 22.0, 0.65),
        ('MICRO_BRAKE', 27.0, 0.75),
    ]
    data, ground_truth = generator.generate_data_with_events(events_to_inject)
    
    # Detect events
    detector = MicroEventDetector(sampling_rate=50)
    detected = detector.detect_all_events(data)
    
    # Create comprehensive output
    output = {
        'metadata': {
            'sampling_rate': 50,
            'duration_seconds': 30,
            'num_samples': len(data),
            'num_events_detected': len(detected),
            'num_events_injected': len(ground_truth)
        },
        'ground_truth': ground_truth,
        'detected_events': detected,
        'data_summary': {
            'ax_range': [float(data['ax'].min()), float(data['ax'].max())],
            'ay_range': [float(data['ay'].min()), float(data['ay'].max())],
            'az_range': [float(data['az'].min()), float(data['az'].max())],
        }
    }
    
    # Save everything
    data.to_csv('viz_data.csv', index=False)
    with open('viz_events.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print("Exported files for visualization:")
    print("  viz_data.csv - IMU time series data")
    print("  viz_events.json - Events and metadata")
    print()
    print("Event type distribution:")
    event_counts = {}
    for event in detected:
        event_type = event['event_type']
        event_counts[event_type] = event_counts.get(event_type, 0) + 1
    
    for event_type, count in sorted(event_counts.items()):
        print(f"  {event_type:25s}: {count}")


# ============================================================================
# EXAMPLE 10: Performance Profiling
# ============================================================================

def example_10_performance():
    """Measure processing performance."""
    print("\n" + "="*60)
    print("EXAMPLE 10: Performance Profiling")
    print("="*60)
    
    import time
    
    durations = [10, 30, 60, 120]  # seconds
    
    print(f"{'Duration':>10s} {'Samples':>10s} {'Time':>10s} {'Rate':>15s}")
    print("-" * 50)
    
    for duration in durations:
        # Generate data
        generator = SyntheticIMUGenerator(sampling_rate=50, 
                                         duration_seconds=duration)
        data = generator.generate_baseline_motion()
        
        # Time the detection
        detector = MicroEventDetector(sampling_rate=50)
        start_time = time.time()
        events = detector.detect_all_events(data)
        elapsed = time.time() - start_time
        
        samples_per_sec = len(data) / elapsed
        
        print(f"{duration:>10d}s {len(data):>10d} "
              f"{elapsed:>9.3f}s {samples_per_sec:>13.1f} samp/s")


# ============================================================================
# MAIN FUNCTION - Run all examples
# ============================================================================

def run_all_examples():
    """Run all example functions."""
    examples = [
        example_1_basic_detection,
        example_2_specific_event,
        example_3_process_csv,
        example_4_custom_severity,
        example_5_batch_processing,
        example_6_streaming,
        example_7_severity_filtering,
        example_8_ground_truth_comparison,
        example_9_export_for_viz,
        example_10_performance,
    ]
    
    print("\n" + "="*60)
    print("MICRO EVENT DETECTION - EXAMPLE USAGE SCRIPTS")
    print("="*60)
    print()
    print(f"Running {len(examples)} examples...")
    
    for i, example_func in enumerate(examples, 1):
        try:
            example_func()
        except Exception as e:
            print(f"\n✗ Example {i} failed: {e}")
    
    print("\n" + "="*60)
    print("ALL EXAMPLES COMPLETED")
    print("="*60)
    print()
    print("Generated files:")
    print("  • example_data.csv")
    print("  • example_results.json")
    print("  • batch_data_*.csv")
    print("  • batch_results.json")
    print("  • viz_data.csv")
    print("  • viz_events.json")
    print()


if __name__ == '__main__':
    run_all_examples()
