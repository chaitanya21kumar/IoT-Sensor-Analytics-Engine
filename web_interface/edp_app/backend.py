"""
EDP Fruit Scanner — Python Backend
Reads AS7265x via Arduino USB Serial, runs ML model, serves results to browser.

Usage:
    python backend.py

Then open: http://localhost:5000
"""

import os, sys, time, json, threading
import numpy as np
import pandas as pd
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS

# ── Try importing serial (optional at startup, needed for actual scan)
try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False
    print("[WARN] pyserial not installed — serial scanning disabled")

# ── Try importing sklearn
try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("[WARN] scikit-learn not installed — ML scoring disabled")

# ──────────────────────────────────────────────
#  CONFIG
# ──────────────────────────────────────────────
BAUD          = 9600
READ_TIMEOUT  = 5      # seconds to wait for sensor response
STATIC_DIR    = os.path.join(os.path.dirname(__file__), "static")
DATA_CSV      = os.path.join(os.path.dirname(__file__), "apples.csv")

CHANNELS = ['A','B','C','D','E','F','G','H','R','I','S','J','T','U','V','W','K','L']

app = Flask(__name__, static_folder=STATIC_DIR)
CORS(app)

# ──────────────────────────────────────────────
#  GLOBAL STATE
# ──────────────────────────────────────────────
serial_port  = None          # active serial connection
serial_lock  = threading.Lock()
model_inf    = None          # RandomForest for Infection
model_ready  = False

# ──────────────────────────────────────────────
#  MATH ENGINE  (mirrors data_visualisation.ipynb)
# ──────────────────────────────────────────────
def clamp(x, lo=0.0, hi=1.0):
    return float(np.clip(x, lo, hi))

def compute_scores(r: dict) -> dict:
    """r: dict with keys A..L as floats"""
    eps = 0.01

    VIS = r['A']+r['B']+r['C']+r['D']+r['E']+r['F']+r['G']+r['H']
    NIR = r['T']+r['U']+r['V']+r['W']+r['K']+r['L']

    R_NV     = NIR / (VIS + eps)
    R_RE     = r['S'] / (r['R'] + eps)
    WRI      = r['L'] / (r['W'] + eps)
    nir_vals = np.array([r['T'], r['U'], r['V'], r['W']])
    sigma_NIR = float(np.std(nir_vals))

    # ── Purity
    P1 = clamp(R_NV / 8)
    P2 = clamp(1 - WRI / 0.3)
    P3 = clamp(1 - sigma_NIR / 10)
    Purity = 100 * (0.4*P1 + 0.4*P2 + 0.2*P3)

    # ── Infection (formula)
    I1 = clamp(1 - r['L'] / 40)
    I2 = clamp(1 - (R_RE - 1) / 4)
    I3 = clamp(1 - r['W'] / 50)
    Infection_formula = 100 * (0.5*I1 + 0.3*I2 + 0.2*I3)

    # ── Quality
    Slope = (r['W'] - r['T']) / (860 - 730)
    Q1 = clamp(Slope / 0.2)
    Q2 = clamp(1 - r['L'] / 35)
    Q3 = clamp(R_RE / 5)
    Quality = 100 * (0.4*Q1 + 0.4*Q2 + 0.2*Q3)

    # ── ML Infection (if model loaded)
    infection_ml = None
    if model_ready and model_inf is not None:
        features = [[
            r['T'], r['U'], r['V'], r['W'], r['K'], r['L'],
            r['R'], r['S'],
            R_RE, WRI, sigma_NIR
        ]]
        inf_pred = float(model_inf.predict(features)[0])
        infection_ml = float(np.clip(inf_pred, 0, 100))

    # ── Hybrid Final Score (from Model_V1.ipynb)
    if infection_ml is not None:
        freshness = min(Quality * 1.2, 100)
        infection_ml = min(infection_ml, 35)   # cap as in notebook
        FinalScore = 0.8 * freshness + 0.3 * infection_ml
    else:
        FinalScore = 0.4*Purity + 0.3*Infection_formula + 0.3*Quality

    FinalScore = float(np.clip(FinalScore, 0, 100))

    # ── Labels (from Model_V1.ipynb)
    freshness_val = min(Quality * 1.2, 100)
    if freshness_val >= 70:   freshness_label = "Excellent"
    elif freshness_val >= 55: freshness_label = "Fresh"
    elif freshness_val >= 40: freshness_label = "Moderate"
    else:                     freshness_label = "Poor"

    inf_for_label = infection_ml if infection_ml is not None else Infection_formula
    if inf_for_label <= 20:   infection_label = "Low Risk"
    elif inf_for_label <= 40: infection_label = "Moderate Risk"
    else:                     infection_label = "High Risk"

    if FinalScore >= 75:    verdict = "GOOD"
    elif FinalScore >= 60:  verdict = "AVERAGE"
    else:                   verdict = "BAD"

    return {
        "indices": {
            "VIS": round(VIS, 3),
            "NIR": round(NIR, 3),
            "R_NV": round(R_NV, 4),
            "R_RE": round(R_RE, 4),
            "WRI": round(WRI, 4),
            "sigma_NIR": round(sigma_NIR, 4),
        },
        "scores": {
            "Purity":    round(Purity, 2),
            "Infection": round(infection_ml if infection_ml is not None else Infection_formula, 2),
            "Infection_formula": round(Infection_formula, 2),
            "Infection_ml":      round(infection_ml, 2) if infection_ml is not None else None,
            "Quality":   round(Quality, 2),
            "FinalScore": round(FinalScore, 2),
        },
        "labels": {
            "freshness": freshness_label,
            "infection": infection_label,
            "verdict":   verdict,
        },
        "ml_used": infection_ml is not None,
    }

# ──────────────────────────────────────────────
#  ML TRAINING  (runs once at startup)
# ──────────────────────────────────────────────
def train_model():
    global model_inf, model_ready
    if not ML_AVAILABLE:
        return

    if not os.path.exists(DATA_CSV):
        print(f"[ML] apples.csv not found at {DATA_CSV} — skipping ML training")
        return

    try:
        df = pd.read_csv(DATA_CSV)
        FEATURE_COLS = ['T','U','V','W','K','L','R','S','R_RE','WRI','sigma_NIR']

        # Check all columns exist
        missing = [c for c in FEATURE_COLS + ['Infection'] if c not in df.columns]
        if missing:
            print(f"[ML] Missing columns in CSV: {missing} — skipping")
            return

        X = df[FEATURE_COLS].dropna()
        y = df.loc[X.index, 'Infection']

        if len(X) < 5:
            print(f"[ML] Not enough data ({len(X)} rows) to train — skipping")
            return

        model_inf = RandomForestRegressor(n_estimators=100, random_state=42)
        model_inf.fit(X, y)
        model_ready = True
        print(f"[ML] RandomForest trained on {len(X)} samples ✓")
    except Exception as e:
        print(f"[ML] Training failed: {e}")

# ──────────────────────────────────────────────
#  SERIAL HELPERS
# ──────────────────────────────────────────────
def list_ports():
    if not SERIAL_AVAILABLE:
        return []
    ports = serial.tools.list_ports.comports()
    return [{"port": p.device, "desc": p.description} for p in ports]

def connect_serial(port):
    global serial_port
    with serial_lock:
        if serial_port and serial_port.is_open:
            serial_port.close()
        serial_port = serial.Serial(port, BAUD, timeout=READ_TIMEOUT)
        time.sleep(2)          # Arduino reset time
        serial_port.flushInput()
        # drain any startup header
        if serial_port.in_waiting:
            serial_port.readline()
    print(f"[Serial] Connected to {port}")

def read_sensor() -> dict:
    """Send READ command, parse CSV response → dict of floats"""
    with serial_lock:
        if not serial_port or not serial_port.is_open:
            raise RuntimeError("Serial port not connected")

        serial_port.flushInput()
        serial_port.write(b"READ\n")
        time.sleep(0.5)

        deadline = time.time() + READ_TIMEOUT
        while time.time() < deadline:
            line = serial_port.readline().decode(errors='ignore').strip()
            if not line:
                continue
            if line.startswith("A,B,C") or line.startswith("ERROR"):
                continue    # skip header or error lines
            values = line.split(",")
            if len(values) == 18:
                return {CHANNELS[i]: float(values[i]) for i in range(18)}

        raise RuntimeError("Sensor did not respond in time")

# ──────────────────────────────────────────────
#  API ROUTES
# ──────────────────────────────────────────────

@app.route("/api/ports", methods=["GET"])
def api_ports():
    """List available serial ports"""
    return jsonify({"ports": list_ports()})


@app.route("/api/connect", methods=["POST"])
def api_connect():
    """Connect to a serial port. Body: {"port": "/dev/ttyACM0"}"""
    data = request.get_json(force=True)
    port = data.get("port", "")
    if not port:
        return jsonify({"error": "port required"}), 400
    if not SERIAL_AVAILABLE:
        return jsonify({"error": "pyserial not installed"}), 500
    try:
        connect_serial(port)
        return jsonify({"ok": True, "port": port})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/scan", methods=["GET"])
def api_scan():
    """
    Read sensor → compute all scores → return JSON.
    Also accepts raw channel values as query params for testing:
      /api/scan?A=7.82&B=8.67&...
    """
    # Manual override via query params (for testing without hardware)
    if request.args.get('A'):
        try:
            raw = {ch: float(request.args.get(ch, 0)) for ch in CHANNELS}
        except ValueError:
            return jsonify({"error": "Invalid channel value in query params"}), 400
    else:
        # Read from actual sensor
        try:
            raw = read_sensor()
        except RuntimeError as e:
            return jsonify({"error": str(e)}), 503
        except Exception as e:
            return jsonify({"error": f"Serial error: {e}"}), 500

    scores = compute_scores(raw)

    return jsonify({
        "raw":     {ch: round(raw[ch], 4) for ch in CHANNELS},
        **scores,
        "timestamp": time.time(),
    })


@app.route("/api/demo", methods=["GET"])
def api_demo():
    """Return results for a demo apple reading (no hardware needed)"""
    demo_raw = {
        'A':1.248,'B':1.542,'C':1.964,'D':0.765,'E':1.210,'F':0.862,
        'G':0.500,'H':0.470,'R':3.841,'I':1.292,'S':25.032,'J':1.876,
        'T':12.484,'U':13.424,'V':17.010,'W':18.982,'K':2.000,'L':0.930
    }
    scores = compute_scores(demo_raw)
    return jsonify({
        "raw": demo_raw,
        **scores,
        "timestamp": time.time(),
        "demo": True,
    })


@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify({
        "serial_connected": bool(serial_port and serial_port.is_open),
        "serial_port":      serial_port.port if (serial_port and serial_port.is_open) else None,
        "ml_ready":         model_ready,
        "ml_available":     ML_AVAILABLE,
    })


# ── Serve frontend
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_static(path):
    if path and os.path.exists(os.path.join(STATIC_DIR, path)):
        return send_from_directory(STATIC_DIR, path)
    return send_from_directory(STATIC_DIR, "index.html")


# ──────────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  EDP Fruit Scanner — Backend")
    print("=" * 50)

    # Train ML model
    train_model()

    print(f"\n[Server] Starting on http://localhost:5000")
    print("[Server] Open your browser at http://localhost:5000\n")

    app.run(host="0.0.0.0", port=5000, debug=False)
