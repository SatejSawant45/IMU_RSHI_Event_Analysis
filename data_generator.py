"""
Synthetic IMU Data Generator for Micro Event Detection
Generates realistic IMU data with injected micro events
"""

import numpy as np
import pandas as pd


class SyntheticIMUGenerator:
    """
    Generates synthetic IMU data simulating vehicle motion with injected micro events.
    
    Coordinate frame (device frame):
    - ax: forward/backward acceleration
    - ay: left/right acceleration  
    - az: up/down acceleration (includes gravity)
    - gx, gy, gz: angular velocities around respective axes
    """
    
    def __init__(self, sampling_rate=50, duration_seconds=60):
        """
        Initialize the generator.
        
        Args:
            sampling_rate: Sampling frequency in Hz (default 50)
            duration_seconds: Total duration of data to generate
        """
        self.sampling_rate = sampling_rate
        self.duration = duration_seconds
        self.dt = 1.0 / sampling_rate
        self.num_samples = int(duration_seconds * sampling_rate)
        
        # Generate time array in nanoseconds
        self.timestamps_ns = np.arange(self.num_samples) * (10**9 / sampling_rate)
        self.timestamps_s = self.timestamps_ns / 10**9
        
    def generate_baseline_motion(self):
        """
        Generate baseline vehicle motion without micro events.
        Simulates normal driving with gravity, minor vibrations, and smooth motion.
        
        Returns:
            DataFrame with columns: timestamp_ns, ax, ay, az, gx, gy, gz
        """
        # Baseline accelerations
        # ax: small forward motion variations (0 to 1 m/s^2)
        ax = 0.3 * np.sin(2 * np.pi * 0.1 * self.timestamps_s) + \
             0.1 * np.random.randn(self.num_samples)
        
        # ay: small lateral variations
        ay = 0.15 * np.sin(2 * np.pi * 0.05 * self.timestamps_s) + \
             0.05 * np.random.randn(self.num_samples)
        
        # az: gravity component (~9.81) plus minor road vibrations
        az = 9.81 + 0.2 * np.sin(2 * np.pi * 0.3 * self.timestamps_s) + \
             0.1 * np.random.randn(self.num_samples)
        
        # Gyroscope: small angular velocities (normal steering adjustments)
        gx = 0.02 * np.sin(2 * np.pi * 0.08 * self.timestamps_s) + \
             0.01 * np.random.randn(self.num_samples)
        gy = 0.03 * np.sin(2 * np.pi * 0.06 * self.timestamps_s) + \
             0.01 * np.random.randn(self.num_samples)
        gz = 0.025 * np.sin(2 * np.pi * 0.04 * self.timestamps_s) + \
             0.01 * np.random.randn(self.num_samples)
        
        df = pd.DataFrame({
            'timestamp_ns': self.timestamps_ns.astype(np.int64),
            'ax': ax,
            'ay': ay,
            'az': az,
            'gx': gx,
            'gy': gy,
            'gz': gz
        })
        
        return df
    
    def inject_micro_brake(self, data, timestamp, severity=0.7):
        """
        Inject a MICRO_BRAKE event: negative acceleration spike.
        
        Args:
            data: DataFrame with IMU data
            timestamp: Event start time in seconds
            severity: Event severity (0.0 to 1.0)
            
        Returns:
            Modified DataFrame and event metadata
        """
        idx_start = int(timestamp * self.sampling_rate)
        duration_samples = int(0.15 * self.sampling_rate)  # ~150ms event
        
        if idx_start + duration_samples >= len(data):
            return data, None
        
        # Create negative acceleration pulse
        t_event = np.linspace(0, 1, duration_samples)
        # Gaussian-like pulse shape
        pulse = -severity * 6.0 * np.exp(-((t_event - 0.5) ** 2) / 0.05)
        
        data.loc[idx_start:idx_start+duration_samples-1, 'ax'] += pulse
        
        event_metadata = {
            'event_type': 'MICRO_BRAKE',
            'timestamp': timestamp,
            'duration_ms': duration_samples / self.sampling_rate * 1000,
            'severity': severity,
            'segment_id': 'mock_segment'
        }
        
        return data, event_metadata
    
    def inject_micro_acceleration(self, data, timestamp, severity=0.6):
        """
        Inject a MICRO_ACCELERATION event: positive acceleration spike.
        
        Args:
            data: DataFrame with IMU data
            timestamp: Event start time in seconds
            severity: Event severity (0.0 to 1.0)
            
        Returns:
            Modified DataFrame and event metadata
        """
        idx_start = int(timestamp * self.sampling_rate)
        duration_samples = int(0.2 * self.sampling_rate)  # ~200ms event
        
        if idx_start + duration_samples >= len(data):
            return data, None
        
        # Create positive acceleration pulse
        t_event = np.linspace(0, 1, duration_samples)
        pulse = severity * 5.0 * np.exp(-((t_event - 0.5) ** 2) / 0.05)
        
        data.loc[idx_start:idx_start+duration_samples-1, 'ax'] += pulse
        
        event_metadata = {
            'event_type': 'MICRO_ACCELERATION',
            'timestamp': timestamp,
            'duration_ms': duration_samples / self.sampling_rate * 1000,
            'severity': severity,
            'segment_id': 'mock_segment'
        }
        
        return data, event_metadata
    
    def inject_pothole_impact(self, data, timestamp, severity=0.8):
        """
        Inject a POTHOLE_IMPACT event: sharp vertical acceleration spike.
        
        Args:
            data: DataFrame with IMU data
            timestamp: Event start time in seconds
            severity: Event severity (0.0 to 1.0)
            
        Returns:
            Modified DataFrame and event metadata
        """
        idx_start = int(timestamp * self.sampling_rate)
        duration_samples = int(0.08 * self.sampling_rate)  # ~80ms sharp impact
        
        if idx_start + duration_samples >= len(data):
            return data, None
        
        # Sharp vertical impulse
        t_event = np.linspace(0, 1, duration_samples)
        # Very sharp peak at beginning, then damped oscillation
        impulse = severity * 12.0 * np.exp(-t_event * 10) * np.cos(2 * np.pi * 15 * t_event)
        
        data.loc[idx_start:idx_start+duration_samples-1, 'az'] += impulse
        
        event_metadata = {
            'event_type': 'POTHOLE_IMPACT',
            'timestamp': timestamp,
            'duration_ms': duration_samples / self.sampling_rate * 1000,
            'severity': severity,
            'segment_id': 'mock_segment'
        }
        
        return data, event_metadata
    
    def inject_road_vibration_burst(self, data, timestamp, severity=0.65):
        """
        Inject a ROAD_VIBRATION_BURST event: sustained high frequency vibration.
        
        Args:
            data: DataFrame with IMU data
            timestamp: Event start time in seconds
            severity: Event severity (0.0 to 1.0)
            
        Returns:
            Modified DataFrame and event metadata
        """
        idx_start = int(timestamp * self.sampling_rate)
        duration_samples = int(0.5 * self.sampling_rate)  # ~500ms sustained vibration
        
        if idx_start + duration_samples >= len(data):
            return data, None
        
        # High frequency vibration (20-25 Hz) on vertical axis
        t_event = np.linspace(0, 0.5, duration_samples)
        vibration = severity * 2.5 * np.sin(2 * np.pi * 22 * t_event) * \
                    (1 + 0.3 * np.sin(2 * np.pi * 3 * t_event))  # Amplitude modulation
        
        data.loc[idx_start:idx_start+duration_samples-1, 'az'] += vibration
        
        event_metadata = {
            'event_type': 'ROAD_VIBRATION_BURST',
            'timestamp': timestamp,
            'duration_ms': duration_samples / self.sampling_rate * 1000,
            'severity': severity,
            'segment_id': 'mock_segment'
        }
        
        return data, event_metadata
    
    def inject_lateral_wobble(self, data, timestamp, severity=0.55):
        """
        Inject a LATERAL_WOBBLE event: oscillatory lateral motion.
        
        Args:
            data: DataFrame with IMU data
            timestamp: Event start time in seconds
            severity: Event severity (0.0 to 1.0)
            
        Returns:
            Modified DataFrame and event metadata
        """
        idx_start = int(timestamp * self.sampling_rate)
        duration_samples = int(0.3 * self.sampling_rate)  # ~300ms wobble
        
        if idx_start + duration_samples >= len(data):
            return data, None
        
        # Damped oscillation in lateral acceleration and yaw rate
        t_event = np.linspace(0, 1, duration_samples)
        # Lateral acceleration oscillation (3-4 Hz damped)
        wobble_ay = severity * 3.0 * np.exp(-t_event * 5) * np.sin(2 * np.pi * 3.5 * t_event)
        # Corresponding yaw rate oscillation
        wobble_gz = severity * 0.5 * np.exp(-t_event * 5) * np.sin(2 * np.pi * 3.5 * t_event + np.pi/4)
        
        data.loc[idx_start:idx_start+duration_samples-1, 'ay'] += wobble_ay
        data.loc[idx_start:idx_start+duration_samples-1, 'gz'] += wobble_gz
        
        event_metadata = {
            'event_type': 'LATERAL_WOBBLE',
            'timestamp': timestamp,
            'duration_ms': duration_samples / self.sampling_rate * 1000,
            'severity': severity,
            'segment_id': 'mock_segment'
        }
        
        return data, event_metadata
    
    def generate_data_with_events(self, event_schedule):
        """
        Generate complete IMU data with injected events.
        
        Args:
            event_schedule: List of tuples (event_type, timestamp, severity)
                           e.g., [('MICRO_BRAKE', 10.5, 0.7), ...]
        
        Returns:
            data: DataFrame with IMU data
            ground_truth_events: List of event metadata dictionaries
        """
        # Generate baseline
        data = self.generate_baseline_motion()
        ground_truth_events = []
        
        # Inject events
        for event_type, timestamp, severity in event_schedule:
            if event_type == 'MICRO_BRAKE':
                data, event = self.inject_micro_brake(data, timestamp, severity)
            elif event_type == 'MICRO_ACCELERATION':
                data, event = self.inject_micro_acceleration(data, timestamp, severity)
            elif event_type == 'POTHOLE_IMPACT':
                data, event = self.inject_pothole_impact(data, timestamp, severity)
            elif event_type == 'ROAD_VIBRATION_BURST':
                data, event = self.inject_road_vibration_burst(data, timestamp, severity)
            elif event_type == 'LATERAL_WOBBLE':
                data, event = self.inject_lateral_wobble(data, timestamp, severity)
            else:
                print(f"Warning: Unknown event type '{event_type}'")
                continue
            
            if event is not None:
                ground_truth_events.append(event)
        
        return data, ground_truth_events


def generate_sample_dataset(output_file='sample_imu_data.csv', 
                            ground_truth_file='ground_truth_events.json'):
    """
    Generate a sample dataset with predefined events for testing.
    
    Args:
        output_file: CSV file to save IMU data
        ground_truth_file: JSON file to save ground truth events
    """
    import json
    
    generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=60)
    
    # Define event schedule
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
    
    # Generate data
    data, ground_truth = generator.generate_data_with_events(event_schedule)
    
    # Save data
    data.to_csv(output_file, index=False)
    print(f"Generated IMU data saved to {output_file}")
    
    # Save ground truth
    with open(ground_truth_file, 'w') as f:
        json.dump(ground_truth, f, indent=2)
    print(f"Ground truth events saved to {ground_truth_file}")
    
    return data, ground_truth


if __name__ == '__main__':
    # Generate sample dataset when run as script
    generate_sample_dataset()
