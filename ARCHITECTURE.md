# System Architecture and Flow Diagrams

## Overall System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    MICRO EVENT DETECTION SYSTEM                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐         ┌──────────────────┐
│  DATA SOURCES   │         │  CONFIGURATION   │
├─────────────────┤         ├──────────────────┤
│ • Synthetic Gen │────┐    │ • config.py      │
│ • Real IMU CSV  │    │    │ • Thresholds     │
│ • Mobile App    │    │    │ • Parameters     │
└─────────────────┘    │    └──────────────────┘
                       │              │
                       ▼              ▼
              ┌─────────────────────────────┐
              │   EVENT DETECTOR ENGINE     │
              ├─────────────────────────────┤
              │ 1. Signal Preprocessing     │
              │    • Low-pass filter        │
              │    • High-pass filter       │
              │    • Band-pass filter       │
              │                             │
              │ 2. Window Segmentation      │
              │    • Sliding windows        │
              │    • Overlap handling       │
              │                             │
              │ 3. Feature Extraction       │
              │    • Statistical features   │
              │    • Energy features        │
              │    • Temporal features      │
              │                             │
              │ 4. Event Detection          │
              │    • MICRO_BRAKE            │
              │    • MICRO_ACCELERATION     │
              │    • POTHOLE_IMPACT         │
              │    • ROAD_VIBRATION_BURST   │
              │    • LATERAL_WOBBLE         │
              │                             │
              │ 5. Severity Computation     │
              │    • Normalize features     │
              │    • Weighted combination   │
              └─────────────────────────────┘
                       │
                       ▼
              ┌─────────────────────────────┐
              │   OUTPUT & VISUALIZATION    │
              ├─────────────────────────────┤
              │ • JSON event records        │
              │ • Performance metrics       │
              │ • Plots and charts          │
              │ • Timeline visualization    │
              └─────────────────────────────┘
```

---

## Detection Pipeline Flow

```
┌─────────────┐
│  INPUT CSV  │
│  IMU Data   │
└──────┬──────┘
       │
       │ timestamp_ns, ax, ay, az, gx, gy, gz
       │
       ▼
┌──────────────────────────────────────────────┐
│         PREPROCESSING MODULE                 │
├──────────────────────────────────────────────┤
│                                              │
│  ┌──────────┐    ┌──────────┐    ┌────────┐│
│  │ Low-Pass │───▶│High-Pass │───▶│Band-   ││
│  │ Filter   │    │ Filter   │    │Pass    ││
│  │ 15 Hz    │    │ 0.5 Hz   │    │15-25Hz ││
│  └──────────┘    └──────────┘    └────────┘│
│                                              │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│       SLIDING WINDOW SEGMENTATION            │
├──────────────────────────────────────────────┤
│                                              │
│  Window Size: 150-300ms                      │
│  Overlap: 50%                                │
│  Step: 50-100ms                              │
│                                              │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│         FEATURE EXTRACTION                   │
├──────────────────────────────────────────────┤
│                                              │
│  Statistical    Energy        Temporal       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │• Mean    │  │• RMS     │  │• Zero    │  │
│  │• Std Dev │  │• Energy  │  │  Crossings│ │
│  │• Min/Max │  │• Power   │  │• Peaks   │  │
│  │• Kurtosis│  │          │  │• Frequency│ │
│  └──────────┘  └──────────┘  └──────────┘  │
│                                              │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│      EVENT-SPECIFIC DETECTION LOGIC          │
├──────────────────────────────────────────────┤
│                                              │
│  ┌────────────────┐  ┌────────────────┐    │
│  │ MICRO_BRAKE    │  │ MICRO_ACCEL    │    │
│  │ • ax < -2.5    │  │ • ax > 2.0     │    │
│  │ • 50-300ms     │  │ • 50-400ms     │    │
│  └────────────────┘  └────────────────┘    │
│                                              │
│  ┌────────────────┐  ┌────────────────┐    │
│  │ POTHOLE_IMPACT │  │ ROAD_VIBRATION │    │
│  │ • az > 5.0     │  │ • 15-25Hz      │    │
│  │ • 30-150ms     │  │ • RMS > 1.5    │    │
│  │ • Kurtosis > 2 │  │ • Duration >200│    │
│  └────────────────┘  └────────────────┘    │
│                                              │
│  ┌────────────────┐                         │
│  │ LATERAL_WOBBLE │                         │
│  │ • ay std > 1.5 │                         │
│  │ • gz correlated│                         │
│  │ • 2-5 Hz osc   │                         │
│  └────────────────┘                         │
│                                              │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│       SEVERITY COMPUTATION                   │
├──────────────────────────────────────────────┤
│                                              │
│  Normalize features → [0, 1]                 │
│  Apply weights                               │
│  Combine: severity = Σ(weight × feature)     │
│  Clamp to [0.0, 1.0]                         │
│                                              │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│          JSON OUTPUT                         │
├──────────────────────────────────────────────┤
│  {                                           │
│    "event_type": "POTHOLE_IMPACT",           │
│    "timestamp": 15.42,                       │
│    "duration_ms": 80,                        │
│    "severity": 0.73,                         │
│    "segment_id": "mock_segment"              │
│  }                                           │
└──────────────────────────────────────────────┘
```

---

## Module Interaction Diagram

```
┌─────────────────────────────────────────────────────┐
│                   USER INTERFACE                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐ │
│  │ quick_start  │  │  Jupyter     │  │Command   │ │
│  │ .py          │  │  Notebook    │  │Line      │ │
│  └──────┬───────┘  └──────┬───────┘  └────┬─────┘ │
│         │                 │                │       │
└─────────┼─────────────────┼────────────────┼───────┘
          │                 │                │
          └─────────────────┼────────────────┘
                            │
          ┌─────────────────┴─────────────────┐
          ▼                                   ▼
┌──────────────────────┐          ┌──────────────────────┐
│  data_generator.py   │          │  event_detector.py   │
├──────────────────────┤          ├──────────────────────┤
│                      │          │                      │
│ SyntheticIMUGenerator│          │ MicroEventDetector   │
│ • generate_baseline  │          │ • preprocess_signal  │
│ • inject_micro_brake │          │ • detect_micro_brake │
│ • inject_pothole     │          │ • detect_pothole     │
│ • inject_wobble      │          │ • detect_wobble      │
│ • inject_vibration   │          │ • detect_vibration   │
│ • inject_accel       │          │ • detect_accel       │
│                      │          │ • detect_all_events  │
└──────────┬───────────┘          └──────────┬───────────┘
           │                                 │
           │                                 │
           └─────────────┬───────────────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │     config.py       │
              ├─────────────────────┤
              │ • BRAKE_CONFIG      │
              │ • ACCEL_CONFIG      │
              │ • POTHOLE_CONFIG    │
              │ • VIBRATION_CONFIG  │
              │ • WOBBLE_CONFIG     │
              │ • FILTER_CONFIG     │
              └─────────────────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │   Python Libraries  │
              ├─────────────────────┤
              │ • NumPy             │
              │ • Pandas            │
              │ • SciPy             │
              │ • Matplotlib        │
              └─────────────────────┘
```

---

## Signal Processing Flow per Event Type

### MICRO_BRAKE Detection Flow
```
ax signal
    │
    ▼
Low-pass filter (15 Hz)
    │
    ▼
Find negative peaks (< -2.5 m/s²)
    │
    ▼
Determine event boundaries
(where signal returns to baseline)
    │
    ▼
Validate duration (50-300 ms)
    │
    ▼
Extract features:
• Peak magnitude
• Signal energy
    │
    ▼
Compute severity:
0.6×(mag/8.0) + 0.4×(energy/30.0)
    │
    ▼
Output event record
```

### POTHOLE_IMPACT Detection Flow
```
az signal
    │
    ▼
Remove gravity (-9.81 m/s²)
    │
    ▼
Low-pass filter (15 Hz)
    │
    ▼
Find sharp peaks (|az| > 5.0 m/s²)
    │
    ▼
Extract narrow window (±40 ms)
    │
    ▼
Validate duration (30-150 ms)
    │
    ▼
Compute kurtosis
    │
    ▼
Check kurtosis > 2.0 (sharp impulse)
    │
    ▼
Extract features:
• Peak magnitude
• Signal energy
• Kurtosis
    │
    ▼
Compute severity:
0.5×(mag/15) + 0.3×(energy/50) + 0.2×(kurt/10)
    │
    ▼
Output event record
```

### LATERAL_WOBBLE Detection Flow
```
ay & gz signals
    │
    ▼
Low-pass filter both (15 Hz)
    │
    ▼
Sliding windows (150 ms, 50 ms step)
    │
    ▼
For each window:
• Compute std(ay) and std(gz)
• Count zero crossings
• Compute oscillation frequency
    │
    ▼
Check conditions:
• std(ay) > 1.5
• std(gz) > 0.1
• 2 < freq < 6 Hz
• zero_crossings ≥ 3
    │
    ▼
Extend window forward
(while conditions met)
    │
    ▼
Validate duration (100-600 ms)
    │
    ▼
Compute correlation(ay, gz)
    │
    ▼
Compute severity:
0.7×(std_ay/4.0) + 0.3×correlation
    │
    ▼
Output event record
```

---

## Data Flow in System

```
┌──────────────────────────────────────────────────┐
│              DATA FORMATS                        │
└──────────────────────────────────────────────────┘

INPUT (CSV)
┌─────────────────────────────────────────────────┐
│ timestamp_ns │ ax  │ ay  │ az  │ gx  │ gy │ gz │
├─────────────────────────────────────────────────┤
│ 1000000000   │ 0.5 │ 0.2 │ 9.81│0.01 │0.02│0.01│
│ 1020000000   │ 0.6 │ 0.1 │ 9.80│0.02 │0.01│0.00│
│ ...          │ ... │ ... │ ... │ ... │... │... │
└─────────────────────────────────────────────────┘
         │
         ▼
PANDAS DATAFRAME (in memory)
┌─────────────────────────────────────────────────┐
│ Columns: timestamp_ns, ax, ay, az, gx, gy, gz  │
│ Rows: N samples                                 │
│ Processing: filtering, windowing, features      │
└─────────────────────────────────────────────────┘
         │
         ▼
EVENT RECORDS (Python list of dicts)
┌─────────────────────────────────────────────────┐
│ [                                               │
│   {                                             │
│     "event_type": "MICRO_BRAKE",                │
│     "timestamp": 5.0,                           │
│     "duration_ms": 150,                         │
│     "severity": 0.67,                           │
│     "segment_id": "mock_segment"                │
│   },                                            │
│   ...                                           │
│ ]                                               │
└─────────────────────────────────────────────────┘
         │
         ▼
OUTPUT (JSON file)
┌─────────────────────────────────────────────────┐
│ [                                               │
│   {                                             │
│     "event_type": "POTHOLE_IMPACT",             │
│     "timestamp": 15.42,                         │
│     "duration_ms": 80,                          │
│     "severity": 0.73,                           │
│     "segment_id": "mock_segment"                │
│   }                                             │
│ ]                                               │
└─────────────────────────────────────────────────┘
```

---

## Performance Analysis Flow

```
┌──────────────────────────────────────┐
│      GROUND TRUTH EVENTS             │
│  (Known injected events)             │
└─────────────┬────────────────────────┘
              │
              │
┌─────────────┴────────────────────────┐
│      DETECTED EVENTS                 │
│  (From detection algorithms)         │
└─────────────┬────────────────────────┘
              │
              ▼
┌──────────────────────────────────────┐
│    MATCHING ALGORITHM                │
│  (Time tolerance: ±0.5s)             │
│                                      │
│  For each ground truth event:        │
│    Find nearest detected event       │
│    If |time_diff| < 0.5s:            │
│      Mark as matched                 │
└─────────────┬────────────────────────┘
              │
              ▼
┌──────────────────────────────────────┐
│    COMPUTE METRICS                   │
│                                      │
│  Precision = Matched / Detected      │
│  Recall = Matched / Ground Truth     │
│  F1 = 2 × (P × R) / (P + R)         │
│                                      │
│  Per event type and overall          │
└─────────────┬────────────────────────┘
              │
              ▼
┌──────────────────────────────────────┐
│    VISUALIZATION                     │
│                                      │
│  • Precision/Recall table            │
│  • Timeline comparison               │
│  • Signal plots with markers         │
│  • Severity distribution             │
└──────────────────────────────────────┘
```

---

## File Dependencies

```
quick_start.py
    ├─ data_generator.py
    │   └─ config.py (optional)
    └─ event_detector.py
        └─ config.py (optional)

event_detector.py
    ├─ numpy
    ├─ pandas
    └─ scipy

data_generator.py
    ├─ numpy
    └─ pandas

micro_event_detection.ipynb
    ├─ data_generator.py
    ├─ event_detector.py
    ├─ matplotlib
    └─ json

test_system.py
    ├─ data_generator.py
    └─ event_detector.py
```

---

## Coordinate Frame Reference

```
DEVICE FRAME (Phone mounted in car)
        
        ┌─────────────┐
        │             │
        │   SCREEN    │
        │             │
        │      ↑ az   │
        │      │ (out)│
        │      │      │
        │      └──→   │
        │        ay   │
        │   (right)   │
        │             │
        └─────────────┘
             ↑
             │ ax (top forward)
             │

ACCELEROMETER:
• ax: forward/backward motion
• ay: left/right motion
• az: up/down (includes gravity ~9.81 m/s²)

GYROSCOPE:
• gx: rotation around x-axis (roll)
• gy: rotation around y-axis (pitch)
• gz: rotation around z-axis (yaw)
```

---

## Frequency Domain View

```
SIGNAL FREQUENCY CHARACTERISTICS

 Amplitude
    ▲
    │
    │  ┌───┐ Brake/Accel Events
    │  │   │ (0.5-10 Hz)
    │  │   │
    │  │   └───────┐
    │  │           │ Road Surface
    │  │           │ Vibrations (15-25 Hz)
    │  │           │   ┌───┐
    │  │           │   │   │
    │  │           │   │   │
────┼──┼───────────┴───┴───┴─────────▶ Frequency (Hz)
    0  1    5   10  15  20  25   30

FILTERS APPLIED:
┌────────────────────────────────────┐
│ Low-pass (15 Hz):                  │
│   ▼▼▼▼▼▼▼▼▼▼▼▼▼▼▼▼───────────     │
│   Keep ↑     Cut ↑                 │
│                                    │
│ High-pass (0.5 Hz):                │
│   ───────────▲▲▲▲▲▲▲▲▲▲▲▲▲▲▲▲     │
│   Cut ↑      Keep ↑                │
│                                    │
│ Band-pass (15-25 Hz):              │
│   ───────────▲▲▲▲▲▲───────────     │
│         Keep only ↑                │
└────────────────────────────────────┘
```

---

This architecture documentation provides a visual understanding of how the micro event detection system works at multiple levels of abstraction.
