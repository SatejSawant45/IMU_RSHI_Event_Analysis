# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Test Your Installation
```bash
python test_system.py
```
You should see all tests pass ✓

### Step 3: Run the Demo
```bash
python quick_start.py
```
This will:
- Generate synthetic IMU data
- Inject micro events
- Detect all events
- Save results to JSON
- Show performance metrics

### Step 4: Explore the Jupyter Notebook
```bash
jupyter notebook micro_event_detection.ipynb
```
The notebook contains:
- Interactive visualizations
- Step-by-step detection process
- Performance evaluation
- Detailed plots

---

## 📁 Project Structure

```
finalproject/
├── README.md                          # Complete documentation
├── QUICKSTART.md                      # This file
├── requirements.txt                   # Python dependencies
├── config.py                          # Configuration parameters
│
├── data_generator.py                  # Synthetic IMU data generator
├── event_detector.py                  # Core detection logic
│
├── quick_start.py                     # Quick demo script
├── test_system.py                     # System tests
├── micro_event_detection.ipynb        # Main Jupyter notebook
│
└── (Generated files)
    ├── sample_imu_data.csv            # Sample IMU data
    ├── ground_truth_events.json       # Known events
    ├── detected_events.json           # Detection results
    └── quick_start_visualization.png  # Quick plot
```

---

## 🎯 Three Ways to Use This Project

### Option 1: Quick Demo (Fastest)
```bash
python quick_start.py
```
Best for: Getting immediate results and understanding the system

### Option 2: Jupyter Notebook (Most Interactive)
```bash
jupyter notebook micro_event_detection.ipynb
```
Best for: Exploring, visualizing, and understanding the detection pipeline

### Option 3: Command Line (Production Use)
```bash
# Process your own IMU data file
python event_detector.py your_data.csv output_events.json
```
Best for: Processing real data files

---

## 📊 Working with Your Own Data

### Input File Format
Your CSV file must have these columns (in order):
```
timestamp_ns,ax,ay,az,gx,gy,gz
```

Example:
```csv
timestamp_ns,ax,ay,az,gx,gy,gz
1000000000,0.5,0.2,9.85,0.01,0.02,0.01
1020000000,0.6,0.1,9.80,0.02,0.01,0.00
```

### Column Definitions
- `timestamp_ns`: Time in nanoseconds (integer)
- `ax`: Forward/backward acceleration (m/s²)
- `ay`: Left/right acceleration (m/s²)
- `az`: Up/down acceleration (m/s², includes gravity)
- `gx`: Roll rate (rad/s)
- `gy`: Pitch rate (rad/s)
- `gz`: Yaw rate (rad/s)

### Process Your Data
```python
from event_detector import process_imu_file

data, events = process_imu_file(
    input_file='your_data.csv',
    output_file='detected_events.json',
    sampling_rate=50  # Adjust to your data's sampling rate
)
```

---

## 🎨 Understanding the Output

### JSON Event Format
Each detected event looks like:
```json
{
  "event_type": "POTHOLE_IMPACT",
  "timestamp": 15.42,
  "duration_ms": 80,
  "severity": 0.73,
  "segment_id": "mock_segment"
}
```

### Event Types
1. **MICRO_BRAKE** - Brief braking (negative acceleration)
2. **MICRO_ACCELERATION** - Brief throttle (positive acceleration)
3. **POTHOLE_IMPACT** - Sharp vertical bump
4. **ROAD_VIBRATION_BURST** - Sustained road roughness
5. **LATERAL_WOBBLE** - Steering oscillation

### Severity Scale
- `0.0 - 0.3`: Low severity (minor event)
- `0.3 - 0.6`: Moderate severity
- `0.6 - 0.8`: High severity
- `0.8 - 1.0`: Very high severity (extreme event)

---

## ⚙️ Tuning Detection Parameters

### Quick Tuning
Edit `config.py` to adjust:
- Detection thresholds
- Duration constraints
- Severity weights
- Filter parameters

Example - Make brake detection more sensitive:
```python
# In config.py
BRAKE_CONFIG = {
    'threshold_accel': -2.0,  # Changed from -2.5 (more sensitive)
    'min_duration_ms': 40,    # Changed from 50 (shorter events)
    ...
}
```

### View Current Configuration
```bash
python config.py
```

---

## 🔍 Common Use Cases

### 1. Generate Test Data
```python
from data_generator import generate_sample_dataset

data, ground_truth = generate_sample_dataset(
    output_file='test_data.csv',
    ground_truth_file='test_events.json'
)
```

### 2. Process Real Data
```python
from event_detector import process_imu_file

data, events = process_imu_file('real_drive.csv', 'results.json')
print(f"Detected {len(events)} events")
```

### 3. Detect Specific Event Type
```python
from event_detector import MicroEventDetector
import pandas as pd

data = pd.read_csv('drive_data.csv')
detector = MicroEventDetector(sampling_rate=50)

# Detect only potholes
potholes = detector.detect_pothole_impact(data)
print(f"Found {len(potholes)} potholes")
```

### 4. Custom Event Schedule
```python
from data_generator import SyntheticIMUGenerator

generator = SyntheticIMUGenerator(sampling_rate=50, duration_seconds=30)

custom_events = [
    ('MICRO_BRAKE', 5.0, 0.9),      # Strong brake at 5s
    ('POTHOLE_IMPACT', 10.0, 0.7),  # Medium pothole at 10s
    ('LATERAL_WOBBLE', 15.0, 0.6),  # Wobble at 15s
]

data, events = generator.generate_data_with_events(custom_events)
```

---

## 📈 Performance Tips

### For Real-Time Processing
- Use lower sampling rate if possible (25 Hz instead of 50 Hz)
- Process data in chunks
- Skip visualization during detection
- Use faster peak detection algorithms

### For Better Accuracy
- Calibrate thresholds with real data
- Use consistent phone mounting
- Ensure phone is aligned with vehicle axes
- Collect validation dataset with known events

### For Large Datasets
- Process files in batches
- Use multiprocessing for parallel file processing
- Save intermediate results
- Monitor memory usage

---

## 🐛 Troubleshooting

### Test Failures
```bash
# Run tests to identify issues
python test_system.py
```

### Common Issues

**Issue**: "No events detected"
- Check thresholds in `config.py` (may be too strict)
- Verify input data format and sampling rate
- Check if data contains actual events
- Try lowering detection thresholds

**Issue**: "Too many false positives"
- Increase detection thresholds
- Adjust duration constraints
- Check phone mounting stability
- Review severity scores

**Issue**: "ImportError: No module named 'scipy'"
```bash
pip install -r requirements.txt
```

**Issue**: "Sampling rate mismatch"
```python
# Specify correct sampling rate
detector = MicroEventDetector(sampling_rate=YOUR_RATE)
```

**Issue**: "Invalid CSV format"
- Ensure columns are: `timestamp_ns,ax,ay,az,gx,gy,gz`
- Check for missing values
- Verify timestamp is in nanoseconds
- Check data types (numeric values)

---

## 📚 Next Steps

### 1. Read Full Documentation
```bash
# Open in your browser or text editor
cat README.md
```

### 2. Experiment with Notebook
- Modify event injection parameters
- Try different filter settings
- Visualize your own data
- Compare detection methods

### 3. Integrate with Your App
- Use `event_detector.py` as a module
- Implement real-time processing
- Add GPS segmentation
- Store results in database

### 4. Improve Detection
- Collect labeled real-world data
- Tune thresholds for your use case
- Implement machine learning classifier
- Add context-aware detection

---

## 💡 Tips for Success

1. **Start with synthetic data** to understand the system
2. **Visualize everything** to debug detection issues
3. **Tune one parameter at a time** to see effects
4. **Validate with ground truth** before deploying
5. **Document your threshold choices** for reproducibility

---

## 🎓 Learning Resources

### Understanding IMU Data
- Accelerometer measures linear acceleration
- Gyroscope measures angular velocity
- Coordinate frame matters (device vs vehicle)
- Gravity is always present in accelerometer

### Signal Processing Concepts
- Low-pass filter: removes high-frequency noise
- High-pass filter: removes DC bias and drift
- Bandpass filter: isolates specific frequency range
- Peak detection: finds local maxima/minima

### Event Detection Strategy
1. Preprocess signals (filter, denoise)
2. Extract features (peaks, energy, variance)
3. Apply detection rules (thresholds, patterns)
4. Validate results (duration, shape, context)
5. Compute severity (normalize and combine features)

---

## 🤝 Need Help?

1. Check README.md for detailed documentation
2. Run test_system.py to verify installation
3. Review Jupyter notebook for examples
4. Examine config.py for parameter descriptions
5. Read code comments in Python files

---

## ✅ Checklist for First-Time Users

- [ ] Installed Python dependencies
- [ ] Ran test_system.py successfully
- [ ] Ran quick_start.py demo
- [ ] Opened Jupyter notebook
- [ ] Read event type definitions in README
- [ ] Understood CSV input format
- [ ] Generated synthetic test data
- [ ] Processed test data and got JSON output
- [ ] Visualized detection results
- [ ] Ready to process real data!

---

**Good luck with your final year project! 🎉**
