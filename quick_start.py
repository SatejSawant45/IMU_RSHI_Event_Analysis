#!/usr/bin/env python3
"""
Quick Start Demo - Micro Event Detection
Run this script to see the system in action
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import json
from data_generator import SyntheticIMUGenerator
from event_detector import MicroEventDetector

def main():
    print("=" * 70)
    print("MICRO EVENT DETECTION - QUICK START DEMO")
    print("=" * 70)
    print()
    
    # Step 1: Generate synthetic data
    print("Step 1: Generating synthetic IMU data...")
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=60)
    
    event_schedule = [
        ('MICRO_BRAKE', 5.0, 0.6),
        ('MICRO_ACCELERATION', 10.0, 0.55),
        ('POTHOLE_IMPACT', 15.0, 0.75),
        ('MICRO_BRAKE', 20.0, 0.8),
        ('LATERAL_WOBBLE', 25.0, 0.5),
        ('ROAD_VIBRATION_BURST', 30.0, 0.7),
        ('POTHOLE_IMPACT', 35.0, 0.9),
        ('LATERAL_WOBBLE', 40.0, 0.65),
        ('MICRO_BRAKE', 45.0, 0.5),
        ('MICRO_ACCELERATION', 50.0, 0.7),
    ]
    
    imu_data, ground_truth = generator.generate_data_with_events(event_schedule)
    print(f"✓ Generated {len(imu_data)} IMU samples over {60} seconds")
    print(f"✓ Injected {len(ground_truth)} ground truth events")
    print()
    
    # Step 2: Save data
    print("Step 2: Saving data to files...")
    imu_data.to_csv('sample_imu_data.csv', index=False)
    with open('ground_truth_events.json', 'w') as f:
        json.dump(ground_truth, f, indent=2)
    print("✓ Saved IMU data to: sample_imu_data.csv")
    print("✓ Saved ground truth to: ground_truth_events.json")
    print()
    
    # Step 3: Initialize detector
    print("Step 3: Initializing event detector...")
    detector = MicroEventDetector(sampling_rate=50)
    print("✓ Detector initialized with 50 Hz sampling rate")
    print()
    
    # Step 4: Detect events
    print("Step 4: Running detection algorithms...")
    all_events = detector.detect_all_events(imu_data)
    print(f"✓ Detected {len(all_events)} total events")
    print()
    
    # Step 5: Save results
    print("Step 5: Saving detection results...")
    detector.save_events(all_events, 'detected_events.json')
    print()
    
    # Step 6: Display results
    print("=" * 70)
    print("DETECTION RESULTS")
    print("=" * 70)
    print()
    print(f"{'Event Type':<30} {'Timestamp':>10} {'Duration':>10} {'Severity':>10}")
    print("-" * 70)
    for event in all_events:
        print(f"{event['event_type']:<30} {event['timestamp']:>10.2f}s "
              f"{event['duration_ms']:>9.1f}ms {event['severity']:>10.3f}")
    print()
    
    # Step 7: Evaluate performance
    print("=" * 70)
    print("PERFORMANCE EVALUATION")
    print("=" * 70)
    print()
    
    # Calculate metrics
    tolerance = 0.5  # seconds
    event_types = set([e['event_type'] for e in ground_truth])
    
    print(f"{'Event Type':<30} {'Ground Truth':>12} {'Detected':>10} {'Matched':>10}")
    print("-" * 70)
    
    total_gt = len(ground_truth)
    total_det = len(all_events)
    total_matched = 0
    
    for event_type in sorted(event_types):
        gt_events = [e for e in ground_truth if e['event_type'] == event_type]
        det_events = [e for e in all_events if e['event_type'] == event_type]
        
        matched = 0
        for gt_event in gt_events:
            for det_event in det_events:
                if abs(gt_event['timestamp'] - det_event['timestamp']) <= tolerance:
                    matched += 1
                    total_matched += 1
                    break
        
        print(f"{event_type:<30} {len(gt_events):>12} {len(det_events):>10} {matched:>10}")
    
    print("-" * 70)
    print(f"{'TOTAL':<30} {total_gt:>12} {total_det:>10} {total_matched:>10}")
    print()
    
    precision = total_matched / total_det if total_det > 0 else 0
    recall = total_matched / total_gt if total_gt > 0 else 0
    f1_score = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    
    print(f"Overall Precision: {precision:.1%}")
    print(f"Overall Recall:    {recall:.1%}")
    print(f"F1 Score:          {f1_score:.1%}")
    print()
    
    # Step 8: Quick visualization
    print("Step 8: Creating visualization...")
    fig, axes = plt.subplots(3, 1, figsize=(14, 10))
    time_s = imu_data['timestamp_ns'].values / 1e9
    
    # Plot accelerations
    axes[0].plot(time_s, imu_data['ax'], 'b-', linewidth=0.8, alpha=0.7)
    axes[0].set_ylabel('ax (m/s²)')
    axes[0].set_title('Longitudinal Acceleration')
    axes[0].grid(True, alpha=0.3)
    
    axes[1].plot(time_s, imu_data['ay'], 'g-', linewidth=0.8, alpha=0.7)
    axes[1].set_ylabel('ay (m/s²)')
    axes[1].set_title('Lateral Acceleration')
    axes[1].grid(True, alpha=0.3)
    
    axes[2].plot(time_s, imu_data['az'], 'r-', linewidth=0.8, alpha=0.7)
    axes[2].set_ylabel('az (m/s²)')
    axes[2].set_xlabel('Time (seconds)')
    axes[2].set_title('Vertical Acceleration')
    axes[2].grid(True, alpha=0.3)
    
    # Mark events
    for event in all_events:
        for ax in axes:
            ax.axvline(event['timestamp'], color='red', alpha=0.3, linestyle='--', linewidth=1)
    
    plt.tight_layout()
    plt.savefig('quick_start_visualization.png', dpi=100)
    print("✓ Saved visualization to: quick_start_visualization.png")
    print()
    
    # Final summary
    print("=" * 70)
    print("QUICK START COMPLETE!")
    print("=" * 70)
    print()
    print("Generated files:")
    print("  1. sample_imu_data.csv - Raw IMU sensor data")
    print("  2. ground_truth_events.json - Known injected events")
    print("  3. detected_events.json - Detection results")
    print("  4. quick_start_visualization.png - Quick plot")
    print()
    print("Next steps:")
    print("  1. Open micro_event_detection.ipynb for detailed analysis")
    print("  2. Read README.md for complete documentation")
    print("  3. Modify event_detector.py thresholds for your data")
    print("  4. Test with your own IMU data files")
    print()
    print("To process your own data:")
    print("  python event_detector.py your_data.csv output_events.json")
    print()
    
    return all_events

if __name__ == '__main__':
    main()
