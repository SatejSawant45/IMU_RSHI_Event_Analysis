"""
Micro Event Detector - Core Detection Logic
Detects micro events from raw IMU data using signal processing and feature extraction
"""

import numpy as np
import pandas as pd
from scipy import signal
from scipy.stats import kurtosis
import json


class MicroEventDetector:
    """
    Core detection engine for identifying micro events from IMU sensor data.
    
    Implements detection for:
    - MICRO_BRAKE (fully implemented)
    - MICRO_ACCELERATION (defined logic)
    - POTHOLE_IMPACT (fully implemented)
    - ROAD_VIBRATION_BURST (defined logic)
    - LATERAL_WOBBLE (fully implemented)
    """
    
    def __init__(self, sampling_rate=50):
        """
        Initialize the detector.
        
        Args:
            sampling_rate: Expected sampling frequency in Hz
        """
        self.sampling_rate = sampling_rate
        self.dt = 1.0 / sampling_rate
        
        # Design filters for preprocessing
        self._setup_filters()
        
    def _setup_filters(self):
        """Setup signal processing filters."""
        # Low-pass filter for removing high-frequency noise (cutoff at 15 Hz)
        self.lpf_b, self.lpf_a = signal.butter(4, 15, 
                                                btype='low', 
                                                fs=self.sampling_rate)
        
        # High-pass filter for removing DC bias and gravity (cutoff at 0.5 Hz)
        self.hpf_b, self.hpf_a = signal.butter(4, 0.5, 
                                                btype='high', 
                                                fs=self.sampling_rate)
        
        # Band-pass filter for vibration detection (15-24 Hz)
        nyquist = self.sampling_rate / 2  # Nyquist frequency
        low_cutoff = 15 / nyquist  # Normalize by Nyquist frequency
        high_cutoff = 24 / nyquist  # Slightly below Nyquist frequency
        self.bpf_b, self.bpf_a = signal.butter(4, [low_cutoff, high_cutoff], btype='bandpass')
    
    def preprocess_signal(self, signal_data, filter_type='lowpass'):
        """
        Apply preprocessing filter to signal.
        
        Args:
            signal_data: 1D array of sensor values
            filter_type: 'lowpass', 'highpass', or 'bandpass'
            
        Returns:
            Filtered signal
        """
        if filter_type == 'lowpass':
            return signal.filtfilt(self.lpf_b, self.lpf_a, signal_data)
        elif filter_type == 'highpass':
            return signal.filtfilt(self.hpf_b, self.hpf_a, signal_data)
        elif filter_type == 'bandpass':
            return signal.filtfilt(self.bpf_b, self.bpf_a, signal_data)
        else:
            return signal_data
    
    def extract_sliding_windows(self, data, window_size, overlap=0.5):
        """
        Extract sliding windows from data.
        
        Args:
            data: DataFrame with IMU data
            window_size: Window duration in seconds
            overlap: Overlap ratio (0 to 1)
            
        Returns:
            List of window dictionaries with data and metadata
        """
        window_samples = int(window_size * self.sampling_rate)
        step_samples = int(window_samples * (1 - overlap))
        
        windows = []
        for i in range(0, len(data) - window_samples + 1, step_samples):
            window = {
                'data': data.iloc[i:i+window_samples].copy(),
                'start_idx': i,
                'end_idx': i + window_samples,
                'start_time': data.iloc[i]['timestamp_ns'] / 1e9,
                'end_time': data.iloc[i+window_samples-1]['timestamp_ns'] / 1e9
            }
            windows.append(window)
        
        return windows
    
    def compute_features(self, window_data, signal_name):
        """
        Extract features from a signal window.
        
        Args:
            window_data: DataFrame slice
            signal_name: Name of the signal column
            
        Returns:
            Dictionary of features
        """
        signal_values = window_data[signal_name].values
        
        features = {
            'mean': np.mean(signal_values),
            'std': np.std(signal_values),
            'max': np.max(signal_values),
            'min': np.min(signal_values),
            'peak_to_peak': np.max(signal_values) - np.min(signal_values),
            'rms': np.sqrt(np.mean(signal_values**2)),
            'energy': np.sum(signal_values**2),
            'kurtosis': kurtosis(signal_values),
        }
        
        return features
    
    def detect_micro_brake(self, data, threshold_accel=-2.5, min_duration_ms=50):
        """
        Detect MICRO_BRAKE events: negative acceleration spikes.
        
        Detection logic:
        - Look for negative peaks in longitudinal acceleration (ax)
        - Peak magnitude must exceed threshold
        - Duration must be between 50ms and 300ms
        - Compute severity based on peak magnitude and energy
        
        Args:
            data: DataFrame with IMU data
            threshold_accel: Minimum negative acceleration (m/s^2)
            min_duration_ms: Minimum event duration
            
        Returns:
            List of detected event dictionaries
        """
        # Preprocess ax signal
        ax_filtered = self.preprocess_signal(data['ax'].values, 'lowpass')
        
        # Find negative peaks
        peaks, properties = signal.find_peaks(-ax_filtered, 
                                              height=-threshold_accel,
                                              distance=int(0.3 * self.sampling_rate))
        
        events = []
        for peak_idx in peaks:
            # Determine event boundaries
            # Look backward and forward for where signal returns to baseline
            baseline_threshold = -0.5
            
            start_idx = peak_idx
            while start_idx > 0 and ax_filtered[start_idx] < baseline_threshold:
                start_idx -= 1
            
            end_idx = peak_idx
            while end_idx < len(ax_filtered) - 1 and ax_filtered[end_idx] < baseline_threshold:
                end_idx += 1
            
            duration_ms = (end_idx - start_idx) * self.dt * 1000
            
            # Check duration constraint
            if duration_ms < min_duration_ms or duration_ms > 300:
                continue
            
            # Extract event window
            event_signal = ax_filtered[start_idx:end_idx]
            
            # Compute severity
            peak_magnitude = abs(np.min(event_signal))
            signal_energy = np.sum(event_signal**2)
            
            # Normalize severity to [0, 1]
            # Assume max peak is 8 m/s^2, max energy for 200ms window
            severity_mag = min(peak_magnitude / 8.0, 1.0)
            severity_energy = min(signal_energy / 30.0, 1.0)
            severity = 0.6 * severity_mag + 0.4 * severity_energy
            severity = min(max(severity, 0.0), 1.0)
            
            # Create event record
            event = {
                'event_type': 'MICRO_BRAKE',
                'timestamp': float(data.iloc[start_idx]['timestamp_ns'] / 1e9),
                'duration_ms': float(duration_ms),
                'severity': float(severity),
                'segment_id': 'mock_segment'
            }
            
            events.append(event)
        
        return events
    
    def detect_micro_acceleration(self, data, threshold_accel=2.0, min_duration_ms=50):
        """
        Detect MICRO_ACCELERATION events: positive acceleration spikes.
        
        Detection logic:
        - Look for positive peaks in longitudinal acceleration (ax)
        - Peak magnitude must exceed threshold
        - Duration must be between 50ms and 400ms
        - Compute severity based on peak magnitude and rate of change
        
        Args:
            data: DataFrame with IMU data
            threshold_accel: Minimum positive acceleration (m/s^2)
            min_duration_ms: Minimum event duration
            
        Returns:
            List of detected event dictionaries
        """
        # Preprocess ax signal
        ax_filtered = self.preprocess_signal(data['ax'].values, 'lowpass')
        
        # Find positive peaks
        peaks, properties = signal.find_peaks(ax_filtered, 
                                              height=threshold_accel,
                                              distance=int(0.4 * self.sampling_rate))
        
        events = []
        for peak_idx in peaks:
            # Determine event boundaries
            baseline_threshold = 0.5
            
            start_idx = peak_idx
            while start_idx > 0 and ax_filtered[start_idx] > baseline_threshold:
                start_idx -= 1
            
            end_idx = peak_idx
            while end_idx < len(ax_filtered) - 1 and ax_filtered[end_idx] > baseline_threshold:
                end_idx += 1
            
            duration_ms = (end_idx - start_idx) * self.dt * 1000
            
            # Check duration constraint
            if duration_ms < min_duration_ms or duration_ms > 400:
                continue
            
            # Extract event window
            event_signal = ax_filtered[start_idx:end_idx]
            
            # Compute severity
            peak_magnitude = np.max(event_signal)
            signal_energy = np.sum(event_signal**2)
            
            # Normalize severity to [0, 1]
            severity_mag = min(peak_magnitude / 6.0, 1.0)
            severity_energy = min(signal_energy / 25.0, 1.0)
            severity = 0.65 * severity_mag + 0.35 * severity_energy
            severity = min(max(severity, 0.0), 1.0)
            
            # Create event record
            event = {
                'event_type': 'MICRO_ACCELERATION',
                'timestamp': float(data.iloc[start_idx]['timestamp_ns'] / 1e9),
                'duration_ms': float(duration_ms),
                'severity': float(severity),
                'segment_id': 'mock_segment'
            }
            
            events.append(event)
        
        return events
    
    def detect_pothole_impact(self, data, threshold_accel=5.0, min_duration_ms=30):
        """
        Detect POTHOLE_IMPACT events: sharp vertical acceleration impulses.
        
        Detection logic:
        - Look for sharp peaks in vertical acceleration (az)
        - Must be high magnitude and short duration
        - High kurtosis indicates sharp impulse
        - Severity based on peak magnitude and impulse strength
        
        Args:
            data: DataFrame with IMU data
            threshold_accel: Minimum vertical acceleration spike (m/s^2)
            min_duration_ms: Minimum event duration
            
        Returns:
            List of detected event dictionaries
        """
        # Remove gravity and filter
        az_no_gravity = data['az'].values - 9.81
        az_filtered = self.preprocess_signal(az_no_gravity, 'lowpass')
        
        # Find sharp peaks (both positive and negative)
        peaks_pos, _ = signal.find_peaks(az_filtered, 
                                         height=threshold_accel,
                                         distance=int(0.2 * self.sampling_rate))
        peaks_neg, _ = signal.find_peaks(-az_filtered, 
                                         height=threshold_accel,
                                         distance=int(0.2 * self.sampling_rate))
        
        all_peaks = np.sort(np.concatenate([peaks_pos, peaks_neg]))
        
        events = []
        for peak_idx in all_peaks:
            # Define narrow window around peak (±40ms)
            window_half = int(0.04 * self.sampling_rate)
            start_idx = max(0, peak_idx - window_half)
            end_idx = min(len(az_filtered), peak_idx + window_half)
            
            duration_ms = (end_idx - start_idx) * self.dt * 1000
            
            # Check duration constraint (impacts are short)
            if duration_ms < min_duration_ms or duration_ms > 150:
                continue
            
            # Extract event window
            event_signal = az_filtered[start_idx:end_idx]
            
            # Compute features
            peak_magnitude = np.max(np.abs(event_signal))
            signal_kurtosis = abs(kurtosis(event_signal))
            signal_energy = np.sum(event_signal**2)
            
            # Check kurtosis (impacts have high kurtosis)
            if signal_kurtosis < 2.0:
                continue
            
            # Compute severity
            severity_mag = min(peak_magnitude / 15.0, 1.0)
            severity_energy = min(signal_energy / 50.0, 1.0)
            severity_shape = min(signal_kurtosis / 10.0, 1.0)
            severity = 0.5 * severity_mag + 0.3 * severity_energy + 0.2 * severity_shape
            severity = min(max(severity, 0.0), 1.0)
            
            # Create event record
            event = {
                'event_type': 'POTHOLE_IMPACT',
                'timestamp': float(data.iloc[start_idx]['timestamp_ns'] / 1e9),
                'duration_ms': float(duration_ms),
                'severity': float(severity),
                'segment_id': 'mock_segment'
            }
            
            events.append(event)
        
        return events
    
    def detect_road_vibration_burst(self, data, min_duration_ms=200):
        """
        Detect ROAD_VIBRATION_BURST events: sustained high-frequency vibration.
        
        Detection logic:
        - Apply bandpass filter to isolate high-frequency content (15-25 Hz)
        - Use sliding windows to find sustained high energy regions
        - Duration must be at least 200ms
        - Severity based on RMS energy and duration
        
        Args:
            data: DataFrame with IMU data
            min_duration_ms: Minimum sustained vibration duration
            
        Returns:
            List of detected event dictionaries
        """
        # Remove gravity and apply bandpass filter
        az_no_gravity = data['az'].values - 9.81
        az_vibration = self.preprocess_signal(az_no_gravity, 'bandpass')
        
        # Compute envelope using RMS in sliding window
        window_size = int(0.05 * self.sampling_rate)  # 50ms windows
        envelope = np.array([np.sqrt(np.mean(az_vibration[i:i+window_size]**2)) 
                            for i in range(len(az_vibration) - window_size)])
        
        # Find regions where envelope exceeds threshold
        threshold_rms = 1.5
        above_threshold = envelope > threshold_rms
        
        # Find continuous regions
        events = []
        in_event = False
        start_idx = 0
        
        for i in range(len(above_threshold)):
            if above_threshold[i] and not in_event:
                in_event = True
                start_idx = i
            elif not above_threshold[i] and in_event:
                in_event = False
                end_idx = i
                
                duration_ms = (end_idx - start_idx) * self.dt * 1000
                
                if duration_ms >= min_duration_ms:
                    # Compute severity
                    event_envelope = envelope[start_idx:end_idx]
                    mean_rms = np.mean(event_envelope)
                    max_rms = np.max(event_envelope)
                    
                    severity_intensity = min(mean_rms / 3.0, 1.0)
                    severity_duration = min(duration_ms / 1000.0, 1.0)
                    severity = 0.7 * severity_intensity + 0.3 * severity_duration
                    severity = min(max(severity, 0.0), 1.0)
                    
                    # Create event record
                    event = {
                        'event_type': 'ROAD_VIBRATION_BURST',
                        'timestamp': float(data.iloc[start_idx]['timestamp_ns'] / 1e9),
                        'duration_ms': float(duration_ms),
                        'severity': float(severity),
                        'segment_id': 'mock_segment'
                    }
                    
                    events.append(event)
        
        return events
    
    def detect_lateral_wobble(self, data, threshold_std=1.5, min_duration_ms=100):
        """
        Detect LATERAL_WOBBLE events: oscillatory lateral motion.
        
        Detection logic:
        - Analyze lateral acceleration (ay) and yaw rate (gz)
        - Look for correlated oscillations in both signals
        - Oscillation frequency typically 2-5 Hz
        - Severity based on oscillation amplitude and variance
        
        Args:
            data: DataFrame with IMU data
            threshold_std: Minimum standard deviation for detection
            min_duration_ms: Minimum event duration
            
        Returns:
            List of detected event dictionaries
        """
        # Preprocess signals
        ay_filtered = self.preprocess_signal(data['ay'].values, 'lowpass')
        gz_filtered = self.preprocess_signal(data['gz'].values, 'lowpass')
        
        # Use sliding window to detect oscillatory patterns
        window_size = int(0.15 * self.sampling_rate)  # 150ms windows
        step_size = int(0.05 * self.sampling_rate)    # 50ms step
        
        events = []
        for i in range(0, len(data) - window_size, step_size):
            window_ay = ay_filtered[i:i+window_size]
            window_gz = gz_filtered[i:i+window_size]
            
            # Check for oscillatory behavior
            std_ay = np.std(window_ay)
            std_gz = np.std(window_gz)
            
            # Count zero crossings (indicator of oscillation)
            zero_crossings_ay = np.sum(np.diff(np.sign(window_ay)) != 0)
            zero_crossings_gz = np.sum(np.diff(np.sign(window_gz)) != 0)
            
            # Oscillation frequency (Hz)
            freq_ay = zero_crossings_ay / 2 / (window_size * self.dt)
            
            # Check conditions
            if (std_ay > threshold_std and std_gz > 0.1 and 
                2 < freq_ay < 6 and zero_crossings_ay >= 3):
                
                # Extend window to find full event duration
                start_idx = i
                end_idx = i + window_size
                
                # Try to extend forward
                while end_idx < len(ay_filtered) - window_size:
                    next_window = ay_filtered[end_idx:end_idx+window_size]
                    if np.std(next_window) > threshold_std * 0.7:
                        end_idx += step_size
                    else:
                        break
                
                duration_ms = (end_idx - start_idx) * self.dt * 1000
                
                # Check duration constraint
                if duration_ms < min_duration_ms or duration_ms > 600:
                    continue
                
                # Compute severity
                event_ay = ay_filtered[start_idx:end_idx]
                event_gz = gz_filtered[start_idx:end_idx]
                
                severity_amplitude = min(np.std(event_ay) / 4.0, 1.0)
                severity_correlation = min(abs(np.corrcoef(event_ay, event_gz)[0, 1]), 1.0)
                severity = 0.7 * severity_amplitude + 0.3 * severity_correlation
                severity = min(max(severity, 0.0), 1.0)
                
                # Create event record
                event = {
                    'event_type': 'LATERAL_WOBBLE',
                    'timestamp': float(data.iloc[start_idx]['timestamp_ns'] / 1e9),
                    'duration_ms': float(duration_ms),
                    'severity': float(severity),
                    'segment_id': 'mock_segment'
                }
                
                events.append(event)
                
                # Skip ahead to avoid duplicate detection
                i = end_idx
        
        return events
    
    def detect_all_events(self, data):
        """
        Run all detection algorithms on the data.
        
        Args:
            data: DataFrame with IMU data
            
        Returns:
            List of all detected events, sorted by timestamp
        """
        all_events = []
        
        # Detect each event type
        all_events.extend(self.detect_micro_brake(data))
        all_events.extend(self.detect_micro_acceleration(data))
        all_events.extend(self.detect_pothole_impact(data))
        all_events.extend(self.detect_road_vibration_burst(data))
        all_events.extend(self.detect_lateral_wobble(data))
        
        # Sort by timestamp
        all_events.sort(key=lambda x: x['timestamp'])
        
        return all_events
    
    def save_events(self, events, output_file='detected_events.json'):
        """
        Save detected events to JSON file.
        
        Args:
            events: List of event dictionaries
            output_file: Output file path
        """
        with open(output_file, 'w') as f:
            json.dump(events, f, indent=2)
        print(f"Saved {len(events)} events to {output_file}")


def process_imu_file(input_file, output_file='detected_events.json', sampling_rate=50):
    """
    Process an IMU data file and detect micro events.
    
    Args:
        input_file: Path to CSV file with IMU data
        output_file: Path to save detected events JSON
        sampling_rate: Expected sampling rate in Hz
        
    Returns:
        DataFrame of IMU data and list of detected events
    """
    # Load data
    data = pd.read_csv(input_file)
    
    # Validate columns
    required_columns = ['timestamp_ns', 'ax', 'ay', 'az', 'gx', 'gy', 'gz']
    if not all(col in data.columns for col in required_columns):
        raise ValueError(f"Input file must contain columns: {required_columns}")
    
    # Create detector
    detector = MicroEventDetector(sampling_rate=sampling_rate)
    
    # Detect events
    print(f"Processing {len(data)} samples...")
    events = detector.detect_all_events(data)
    
    # Save results
    detector.save_events(events, output_file)
    
    return data, events


if __name__ == '__main__':
    # Example usage
    import sys
    
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else 'detected_events.json'
        process_imu_file(input_file, output_file)
    else:
        print("Usage: python event_detector.py <input_csv_file> [output_json_file]")
        print("Example: python event_detector.py sample_imu_data.csv detected_events.json")
