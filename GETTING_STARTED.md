# GETTING_STARTED.md — Complete Setup & Usage Guide

## Quick Start (5 Minutes)

If you **don't have hardware** and just want to explore the codebase:

```bash
# 1. Clone repository
git clone https://github.com/your-username/IoT-Sensor-Analytics-Engine.git
cd IoT-Sensor-Analytics-Engine

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start web server (with dummy data)
cd web_interface/edp_app
python backend.py

# 5. Open browser
# → http://localhost:5000
```

---

## Full Setup (With Hardware)

### Prerequisites Checklist

- [ ] Python 3.8 or newer
- [ ] Arduino Micro or compatible board
- [ ] AS7265x Triad Spectroscopy Sensor (SparkFun)
- [ ] USB cable (for Arduino)
- [ ] I²C jumper wires (for sensor connection)
- [ ] macOS/Linux (Windows requires USB drivers)

### Step 1: Hardware Assembly

#### 1A. Arduino → Computer

1. Plug Arduino Micro into USB port
2. Verify LED lights up (power indicator)
3. Check port assignment:
   ```bash
   python -c "import serial.tools.list_ports; ports = list(serial.tools.list_ports.comports()); print([p.device for p in ports])"
   ```
   
   **Example outputs:**
   - macOS: `/dev/cu.usbmodem101`, `/dev/cu.usbmodem142401`
   - Linux: `/dev/ttyACM0`, `/dev/ttyACM1`
   - Windows: `COM3`, `COM4`

#### 1B. Sensor → Arduino (I²C Connection)

| Sensor Pin | Arduino Pin | Wire Color |
|-----------|------------|-----------|
| GND | GND | Black |
| VCC | 5V | Red |
| SDA | 2 (SDA) | Blue |
| SCL | 3 (SCL) | Green |

**Visual Diagram:**
```
AS7265x Sensor
┌─────────────┐
│  GND  VCC   │
│  SDA  SCL   │
└─┬───┬───┬───┘
  │   │   │
  │   │   └─→ Arduino pin 3 (SCL)
  │   └─────→ Arduino pin 2 (SDA)
  └─────────→ Arduino GND
```

### Step 2: Firmware Upload

1. **Install Arduino IDE** (if not already installed)
   ```bash
   # macOS:
   brew install --cask arduino
   
   # Linux:
   sudo apt-get install arduino
   ```

2. **Install AS7265x Library**
   - Open Arduino IDE
   - Sketch → Include Library → Manage Libraries
   - Search: "SparkFun AS7265X"
   - Click "Install" (latest version)

3. **Flash the firmware**
   - File → Open → `firmware/edp.ino`
   - Select Board: Tools → Board → Arduino Micro
   - Select Port: Tools → Port → (your Arduino port)
   - Click **Upload** (wait 10 seconds)
   - Open Serial Monitor (Tools → Serial Monitor, 9600 baud)
   - Should see:
     ```
     AS7265x connected!
     Spectral Data:
     A: 2145
     B: 2340
     ...
     ```

4. **Verify Sensor Works**
   - Serial Monitor shows 18 channels (A—L)
   - Values should be ~1000—3000 range
   - Wave hand over sensor → values change

### Step 3: Python Environment Setup

```bash
# Navigate to project root
cd IoT-Sensor-Analytics-Engine

# Create virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate          # macOS/Linux
# OR
venv\Scripts\activate              # Windows PowerShell
# OR  
venv\Scripts\activate.bat          # Windows CMD
```

**Verify activation:**
```bash
which python   # Should show: .../venv/bin/python
python --version # Should show: Python 3.8+
```

### Step 4: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install from requirements.txt
pip install -r requirements.txt

# Verify key packages
python -c "import serial, pandas, sklearn; print('✓ All packages imported successfully')"
```

**Expected output:**
```
✓ All packages imported successfully
```

If error occurs, see [Troubleshooting](#troubleshooting) section.

### Step 5: Configure Hardware Ports

The system needs to know which USB port your Arduino is connected to.

#### Option A: Auto-Detection (Recommended)

```bash
python -c "import serial.tools.list_ports; ports = list(serial.tools.list_ports.comports()); [print(f'{p.device}: {p.description}') for p in ports]"
```

Example output:
```
/dev/cu.usbmodem101: Arduino Micro
/dev/cu.Bluetooth-Incoming-Port: n/a
```

#### Option B: Manual Configuration

Edit these files and replace `PORT` variable:

**File 1:** `hardware/logger.py` (line ~6)
```python
PORT = "/dev/cu.usbmodem101"  # ← Change this
BAUD = 9600
```

**File 2:** `data_pipeline/fruit_scanner.py` (line ~15)
```python
PORT = "/dev/cu.usbmodem101"  # ← Change this
BAUD = 9600
```

**File 3:** `web_interface/edp_app/backend.py` (line ~45)
```python
PORT = "/dev/cu.usbmodem101"  # ← Change this
BAUD = 9600
```

---

## Usage Workflows

### Workflow 1: Manual Data Collection (Interactive)

**Best for:** Testing, single samples, debugging

```bash
cd data_pipeline

# Start interactive scanner
python fruit_scanner.py

# You'll be prompted:
# Enter fruit name (e.g., apple, banana, orange): apple
# Enter apple identifier (e.g., 1, 2, 3): 1

# Then prompted for angles:
# Enter angle sequence (comma-separated, e.g., 0,45,90,135,180): 0,45,90

# System will:
# - Scan at 0°   → 6 readings → apple_1_0.csv
# - Scan at 45°  → 6 readings → apple_1_45.csv
# - Scan at 90°  → 6 readings → apple_1_90.csv
# All stored in: fruit_scans/apple/
```

**Output Structure:**
```
fruit_scans/
└── apple/
    ├── apple_1_0.csv    (6 readings at 0°)
    ├── apple_1_45.csv   (6 readings at 45°)
    ├── apple_1_90.csv   (6 readings at 90°)
    └── apple_2_0.csv    (for apple #2, etc.)
```

**CSV Format (Example):**
```
A,B,C,D,E,F,G,H,R,I,S,J,T,U,V,W,K,L
2145,2340,2120,1950,1880,1750,1620,1510,1820,1650,1580,1450,1902,1850,1875,1850,1780,1923
2140,2335,2118,1952,1882,1752,1618,1512,1818,1652,1582,1452,1900,1852,1873,1852,1782,1920
2148,2342,2122,1948,1878,1752,1622,1510,1822,1648,1578,1450,1904,1848,1877,1848,1778,1925
```

---

### Workflow 2: Batch Automated Collection (Unattended)

**Best for:** Collecting large datasets (100+ samples)

```bash
cd data_pipeline

# Batch scanning (configured in code)
python scan_automated.py

# Automatically scans:
# - 5 fruit types
# - 3 samples each
# - 5 angles each
# Total: 75 scans, ~30 minutes unattended

# Output: fruit_scans/apple/, fruit_scans/banana/, etc.
```

**Progress display:**
```
[apple] Scanning fruit #1
  [0°]   ✓ 6 readings recorded
  [45°]  ✓ 6 readings recorded
  [90°]  ✓ 6 readings recorded
  [135°] ✓ 6 readings recorded
  [180°] ✓ 6 readings recorded
[apple] Scanning fruit #2
...
```

---

### Workflow 3: Data Analysis (Jupyter Notebooks)

**Best for:** Exploratory analysis, visualization, feature validation

```bash
cd data_pipeline/EDA

# If you have collected CSV data:
# 1. Combine all scans into single dataset
python csv_combine_mean.py

# 2. Aggregate multi-angle readings
# Output: combined_data.csv (one row per fruit_id)

# 3. Open interactive notebook
jupyter notebook data_visualisation.ipynb

# Then run cells:
# - Cell 1: Load combined_data.csv
# - Cell 2: Visualize spectral profiles (plot)
# - Cell 3: Compute indices (VIS, NIR, ratios)
# - Cell 4: Generate quality scores
# - Cell 5: Export results
```

**Expected Outputs:**
- Spectral signature plots (18 channels per fruit)
- Statistical summaries (mean, std per channel)
- Quality scores (Purity, Infection, Quality)
- CSV export for model training

---

### Workflow 4: Web Dashboard (Real-Time Inference)

**Best for:** Live demonstration, production use

```bash
cd web_interface/edp_app

# Start Flask server
python backend.py

# Output:
# * Running on http://127.0.0.1:5000
# * Press CTRL+C to quit
```

**In browser:**
1. Open `http://localhost:5000`
2. Copy a sample fruit CSV to `web_interface/edp_app/apples.csv`
3. Click **"SCAN"** button
   - Real-time spectral chart updates
   - Shows Purity/Infection/Quality scores
   - Displays "PASS" or "FAIL" verdict
4. View **"HISTORY"** tab
   - See all recent scans
   - Sortable results table

---

## Data Pipelines Explained

### Pipeline A: Manual → Analysis → Predictions

```
User runs fruit_scanner.py
        ↓
Enters: "apple", "1", angles "0,45,90"
        ↓
Hardware reads sensor 6 times per angle
        ↓
CSV files created:
  - fruit_scans/apple/apple_1_0.csv
  - fruit_scans/apple/apple_1_45.csv
  - fruit_scans/apple/apple_1_90.csv
        ↓
User runs csv_combine_mean.py
        ↓
Loads all CSVs → groups by fruit_id
        ↓
Averages multi-angle readings:
  apple_1: avg([apple_1_0, apple_1_45, apple_1_90])
        ↓
Generates features:
  VIS, NIR, R_NV, R_RE, WRI, σ_NIR
        ↓
Output: combined_data.csv (1 row per fruit)
        ↓
User trains ML model (offline)
        ↓
Deploy model to web_interface/edp_app/
        ↓
Web dashboard makes predictions in real-time
```

---

## Advanced Configuration

### Custom Sensor Port (All Scripts)

If your Arduino is on **different port**, update all three files:

1. **hardware/logger.py:**
   ```python
   PORT = "/dev/cu.usbmodem201"  # or COM5, /dev/ttyACM0, etc.
   ```

2. **data_pipeline/fruit_scanner.py:**
   ```python
   PORT = "/dev/cu.usbmodem201"
   ```

3. **web_interface/edp_app/backend.py:**
   ```python
   PORT = "/dev/cu.usbmodem201"
   ```

### Adjust Sensor Parameters

**In firmware (firmware/edp.ino):**
```cpp
sensor.setGain(64);              // 1, 3.7, 16, or 64
sensor.setIntegrationCycles(50); // measurement duration (ms)
```

**In Python (all data capture scripts):**
```python
BAUD = 9600  # Don't change
```

### Multi-Angle Reading Count

**In data_pipeline/fruit_scanner.py:**
```python
READINGS_PER_ANGLE = 6  # Increase for more averaging (slower but accurate)
DELAY_BETWEEN_READS = 0.5  # seconds (sensor cooldown)
```

---

## Troubleshooting

### Problem 1: Serial Connection Error

**Error:**
```
SerialException: [Errno 13] Permission denied: '/dev/ttyACM0'
```

**Solutions:**

Option A (macOS/Linux):
```bash
# Add user to dialout group
sudo usermod -a -G dialout $USER

# Then logout and login, or:
newgrp dialout
```

Option B (macOS specific):
```bash
# Check if ch340 driver installed (Arduino clones)
ls /dev/cu.* | grep -i usbserial

# If not found, install: https://ch340.com/
```

Option C (Verify connection):
```bash
# Unplug, wait 2 seconds, plug back in
# Check device appeared:
ls -la /dev/cu.* | grep -i usb
```

---

### Problem 2: Sensor Not Detected

**Error:**
```
AS7265x not detected. Check wiring.
```

**Solutions:**

1. **Check I²C wires:**
   - SDA (pin 2) ← Blue wire
   - SCL (pin 3) ← Green wire
   - GND ← Black wire
   - 5V ← Red wire

2. **Verify sensor is powered:**
   ```bash
   # Open Arduino Serial Monitor (9600 baud)
   # Should see periodic sensor readings
   ```

3. **Check Arduino firmware:**
   - Re-upload firmware/edp.ino
   - Board: Arduino Micro
   - Port: correct USB port

4. **Try default SparkFun example:**
   - Arduino IDE → File → Examples → SparkFun AS7265X → SENSORTEST
   - Upload and test
   - If works, issue is custom code (not sensor)

---

### Problem 3: ImportError for pandas/sklearn

**Error:**
```
ModuleNotFoundError: No module named 'sklearn'
```

**Solution:**

1. Verify virtual environment is activated:
   ```bash
   which python  # Should show .../venv/bin/python
   ```

2. Reinstall requirements:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Verify packages:
   ```bash
   pip list | grep -E "pandas|scikit-learn|pyserial"
   ```

---

### Problem 4: Low Model Accuracy

**Checklist:**

1. **Enough training data?**
   - Minimum 50 samples per fruit type
   - Check combined_data.csv has > 100 rows

2. **Sensor calibrated?**
   - Was "white reference" scan done at startup?
   - Sensor needs 30 seconds warmup

3. **Features computed correctly?**
   - Run and check combined_data.csv
   - VIS column should have non-zero values
   - NIR column should have non-zero values

4. **Class imbalance?**
   - Check if dataset is biased to one class
   - If yes, use `class_weight='balanced'` in RandomForest

---

### Problem 5: Web Dashboard Not Loading

**Error:**
```
Connection refused: http://localhost:5000
```

**Solutions:**

1. Verify Flask is running:
   ```bash
   cd web_interface/edp_app
   python backend.py
   # Should print: "Running on http://127.0.0.1:5000"
   ```

2. Check port not in use:
   ```bash
   # macOS/Linux
   lsof -i :5000
   
   # If something occupies port 5000, kill it:
   kill -9 <PID>
   ```

3. Try explicit address:
   ```
   http://localhost:5000
   http://127.0.0.1:5000
   http://<your-ip>:5000  (if accessing from different machine)
   ```

---

### Problem 6: CSV Not Found

**Error:**
```
FileNotFoundError: fruit_scans/apple/apple_1.csv not found
```

**Solutions:**

1. Create sample data:
   ```bash
   mkdir -p fruit_scans/apple
   cd fruit_scans/apple
   
   # Create mock CSV (18 columns A-L)
   echo "A,B,C,D,E,F,G,H,R,I,S,J,T,U,V,W,K,L" > apple_1.csv
   echo "2145,2340,2120,1950,1880,1750,1620,1510,1820,1650,1580,1450,1902,1850,1875,1850,1780,1923" >> apple_1.csv
   ```

2. Or run actual scanner:
   ```bash
   cd data_pipeline
   python fruit_scanner.py
   # Interactively scan fruit
   ```

---

## Testing Your Setup

### Test 1: Sensor Connection

```bash
# Terminal 1
cd hardware
python logger.py

# Output:
# --- AS7265x Manual Logger ---
# Press 'r' + ENTER → record reading
# Press 'q' + ENTER → quit
# >

# In terminal, type 'r' and press ENTER:
# > r
# Recorded: ['2145', '2340', '...',  '1923']
# >
```

✓ **If you see recorded values**, sensor is working!

---

### Test 2: Data Pipeline

```bash
# Create sample data (if hardware not available
)
mkdir -p data_pipeline/fruit_scans/apple
cat > data_pipeline/fruit_scans/apple/apple_1.csv << 'EOF'
A,B,C,D,E,F,G,H,R,I,S,J,T,U,V,W,K,L
2145,2340,2120,1950,1880,1750,1620,1510,1820,1650,1580,1450,1902,1850,1875,1850,1780,1923
EOF

# Run preprocessing
cd data_pipeline/EDA
python csv_combine_mean.py

# Check output
ls combined_data.csv  # Should exist
```

✓ **If `combined_data.csv` created**, pipeline works!

---

### Test 3: Web Interface

```bash
cd web_interface/edp_app
python backend.py

# In another terminal:
curl http://localhost:5000/api/scan/status

# Should output:
# {"connected": false, "model_ready": false}
# (false because no hardware, but API is responding)
```

✓ **If JSON response received**, API works!

---

## Next Steps

### Option 1: Collect Real Data

```bash
# Scan 10 apples with hardware
cd data_pipeline
python fruit_scanner.py

# Repeat 10 times, entering fruit_id 1-10
# Scan at angles: 0, 45, 90, 135, 180 (5 angles)
# Each fruit: 5 angles × 6 readings = 30 CSV rows per fruit
# Total: 300 rows across fruit_scans/

# Aggregate
cd EDA
python csv_combine_mean.py
# Produces combined_data.csv (10 rows, one per fruit)
```

### Option 2: Train Custom Model

```bash
# Assuming combined_data.csv with labels
python train_model.py  # (You need to create this)

# This would:
# 1. Load combined_data.csv
# 2. Split into train/test (80/20)
# 3. Train RandomForest for purity/infection/quality
# 4. Evaluate cross-validation
# 5. Save models to models/Model/
```

### Option 3: Deploy to Production

```bash
# Copy models to Flask app
cp models/Model/model_purity.pkl web_interface/edp_app/
cp models/Model/model_infection.pkl web_interface/edp_app/
cp models/Model/model_quality.pkl web_interface/edp_app/
cp models/Model/scaler.pkl web_interface/edp_app/

# Start server with real inference
cd web_interface/edp_app
python backend.py

# Dashboard now shows live predictions!
```

---

## Useful Commands Reference

```bash
# Activate environment
source venv/bin/activate

# Run manual logger
python hardware/logger.py

# Interactive fruit scanner
python data_pipeline/fruit_scanner.py

# Automated batch scanner
python data_pipeline/scan_automated.py

# Data aggregation
cd data_pipeline/EDA && python csv_combine_mean.py

# Start web server
cd web_interface/edp_app && python backend.py

# Check installed packages
pip list

# Deactivate environment
deactivate

# Find Arduino port
python -c "import serial.tools.list_ports; [print(p) for p in serial.tools.list_ports.comports()]"
```

---

## Getting Help

If stuck:

1. **Check logs:**
   ```bash
   # Check error message carefully
   python script.py 2>&1 | head -20
   ```

2. **Test dependencies:**
   ```bash
   python -c "import pandas, numpy, sklearn, serial; print('OK')"
   ```

3. **Verify hardware:**
   ```bash
   # Open Arduino IDE Serial Monitor (9600 baud)
   # Should see continuous sensor output
   ```

4. **Refer to:** [ARCHITECTURE.md](ARCHITECTURE.md) for deeper system design

---

## Summary Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] requirements.txt installed
- [ ] Arduino firmware uploaded
- [ ] Sensor connected and detected
- [ ] Serial port identified and configured
- [ ] `python hardware/logger.py` works
- [ ] `python data_pipeline/fruit_scanner.py` works
- [ ] Flask server starts: `python web_interface/edp_app/backend.py`
- [ ] Web dashboard loads at http://localhost:5000

**Once all checked:** You're ready to start collecting and analyzing spectral data!

---

**Last Updated:** April 2026 | **Python:** 3.8—3.11 | **Status:** Production Ready
