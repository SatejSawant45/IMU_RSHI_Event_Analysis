"""
Configuration file for micro event detection thresholds and parameters.
Modify these values to tune detection sensitivity for your specific use case.
"""

# Global parameters
SAMPLING_RATE = 50  # Hz - expected IMU sampling rate

# Filter parameters
LOWPASS_CUTOFF = 15  # Hz - cutoff for low-pass filter
HIGHPASS_CUTOFF = 0.5  # Hz - cutoff for high-pass filter
VIBRATION_BAND_LOW = 15  # Hz - lower bound for vibration detection
VIBRATION_BAND_HIGH = 25  # Hz - upper bound for vibration detection
FILTER_ORDER = 4  # Order of Butterworth filters

# MICRO_BRAKE detection parameters
BRAKE_CONFIG = {
    'threshold_accel': -2.5,  # m/s² - minimum negative acceleration
    'min_duration_ms': 50,    # ms - minimum event duration
    'max_duration_ms': 300,   # ms - maximum event duration
    'baseline_threshold': -0.5,  # m/s² - return to baseline threshold
    'severity_weights': {
        'magnitude': 0.6,     # Weight for peak magnitude
        'energy': 0.4         # Weight for signal energy
    },
    'normalization': {
        'max_magnitude': 8.0,  # m/s² - expected maximum brake magnitude
        'max_energy': 30.0     # Expected maximum signal energy
    }
}

# MICRO_ACCELERATION detection parameters
ACCEL_CONFIG = {
    'threshold_accel': 2.0,   # m/s² - minimum positive acceleration
    'min_duration_ms': 50,    # ms - minimum event duration
    'max_duration_ms': 400,   # ms - maximum event duration
    'baseline_threshold': 0.5,  # m/s² - return to baseline threshold
    'severity_weights': {
        'magnitude': 0.65,    # Weight for peak magnitude
        'energy': 0.35        # Weight for signal energy
    },
    'normalization': {
        'max_magnitude': 6.0,  # m/s² - expected maximum acceleration magnitude
        'max_energy': 25.0     # Expected maximum signal energy
    }
}

# POTHOLE_IMPACT detection parameters
POTHOLE_CONFIG = {
    'threshold_accel': 5.0,   # m/s² - minimum vertical acceleration spike
    'min_duration_ms': 30,    # ms - minimum event duration
    'max_duration_ms': 150,   # ms - maximum event duration
    'window_half_size_ms': 40,  # ms - half-window around peak for analysis
    'min_kurtosis': 2.0,      # Minimum kurtosis for sharp impulse
    'severity_weights': {
        'magnitude': 0.5,     # Weight for peak magnitude
        'energy': 0.3,        # Weight for signal energy
        'shape': 0.2          # Weight for kurtosis (shape)
    },
    'normalization': {
        'max_magnitude': 15.0,  # m/s² - expected maximum impact magnitude
        'max_energy': 50.0,     # Expected maximum signal energy
        'max_kurtosis': 10.0    # Expected maximum kurtosis
    }
}

# ROAD_VIBRATION_BURST detection parameters
VIBRATION_CONFIG = {
    'min_duration_ms': 200,   # ms - minimum sustained vibration duration
    'rms_window_ms': 50,      # ms - window size for RMS computation
    'threshold_rms': 1.5,     # m/s² - minimum RMS for detection
    'severity_weights': {
        'intensity': 0.7,     # Weight for mean RMS intensity
        'duration': 0.3       # Weight for event duration
    },
    'normalization': {
        'max_rms': 3.0,       # m/s² RMS - expected maximum vibration intensity
        'max_duration_ms': 1000.0  # ms - normalization duration
    }
}

# LATERAL_WOBBLE detection parameters
WOBBLE_CONFIG = {
    'threshold_std': 1.5,     # m/s² - minimum std dev for lateral acceleration
    'min_duration_ms': 100,   # ms - minimum event duration
    'max_duration_ms': 600,   # ms - maximum event duration
    'window_size_ms': 150,    # ms - analysis window size
    'step_size_ms': 50,       # ms - window step size
    'min_gz_std': 0.1,        # rad/s - minimum yaw rate std dev
    'freq_range': (2, 6),     # Hz - valid oscillation frequency range
    'min_zero_crossings': 3,  # Minimum number of oscillations
    'extend_threshold_ratio': 0.7,  # Ratio for extending detection window
    'severity_weights': {
        'amplitude': 0.7,     # Weight for oscillation amplitude
        'correlation': 0.3    # Weight for ay-gz correlation
    },
    'normalization': {
        'max_std': 4.0        # m/s² - expected maximum lateral std dev
    }
}

# Detection window parameters
WINDOW_CONFIG = {
    'default_size_s': 0.3,    # seconds - default window size
    'default_overlap': 0.5,   # ratio - default window overlap
}

# Output parameters
OUTPUT_CONFIG = {
    'segment_id': 'mock_segment',  # Placeholder segment identifier
    'precision_digits': 3,         # Decimal places for severity
}

# Visualization parameters (for notebook/plots)
VIZ_CONFIG = {
    'figure_width': 14,       # inches
    'figure_height': 8,       # inches
    'line_width': 0.8,        # plot line width
    'event_marker_alpha': 0.3,  # transparency for event markers
    'grid_alpha': 0.3,        # transparency for grid lines
    'colors': {
        'MICRO_BRAKE': 'red',
        'MICRO_ACCELERATION': 'blue',
        'POTHOLE_IMPACT': 'orange',
        'ROAD_VIBRATION_BURST': 'purple',
        'LATERAL_WOBBLE': 'cyan'
    }
}

# Performance evaluation parameters
EVAL_CONFIG = {
    'time_tolerance_s': 0.5,  # seconds - tolerance for matching ground truth
    'min_severity_threshold': 0.0,  # Filter out very low severity events
}

# Data validation parameters
DATA_CONFIG = {
    'required_columns': ['timestamp_ns', 'ax', 'ay', 'az', 'gx', 'gy', 'gz'],
    'expected_sampling_rate': 50,  # Hz
    'sampling_rate_tolerance': 0.1,  # ±10%
    'max_gap_ms': 100,        # ms - maximum acceptable gap between samples
}

def get_config_summary():
    """Print a summary of current configuration."""
    print("=" * 70)
    print("MICRO EVENT DETECTION - CONFIGURATION SUMMARY")
    print("=" * 70)
    print()
    print(f"Sampling Rate: {SAMPLING_RATE} Hz")
    print()
    print("Detection Thresholds:")
    print(f"  MICRO_BRAKE:           {BRAKE_CONFIG['threshold_accel']:6.2f} m/s²")
    print(f"  MICRO_ACCELERATION:    {ACCEL_CONFIG['threshold_accel']:6.2f} m/s²")
    print(f"  POTHOLE_IMPACT:        {POTHOLE_CONFIG['threshold_accel']:6.2f} m/s²")
    print(f"  ROAD_VIBRATION_BURST:  {VIBRATION_CONFIG['threshold_rms']:6.2f} m/s² RMS")
    print(f"  LATERAL_WOBBLE:        {WOBBLE_CONFIG['threshold_std']:6.2f} m/s² std")
    print()
    print("Duration Constraints (ms):")
    print(f"  MICRO_BRAKE:           {BRAKE_CONFIG['min_duration_ms']:3d} - {BRAKE_CONFIG['max_duration_ms']:3d}")
    print(f"  MICRO_ACCELERATION:    {ACCEL_CONFIG['min_duration_ms']:3d} - {ACCEL_CONFIG['max_duration_ms']:3d}")
    print(f"  POTHOLE_IMPACT:        {POTHOLE_CONFIG['min_duration_ms']:3d} - {POTHOLE_CONFIG['max_duration_ms']:3d}")
    print(f"  ROAD_VIBRATION_BURST:  {VIBRATION_CONFIG['min_duration_ms']:3d}+")
    print(f"  LATERAL_WOBBLE:        {WOBBLE_CONFIG['min_duration_ms']:3d} - {WOBBLE_CONFIG['max_duration_ms']:3d}")
    print()
    print("=" * 70)

if __name__ == '__main__':
    get_config_summary()
