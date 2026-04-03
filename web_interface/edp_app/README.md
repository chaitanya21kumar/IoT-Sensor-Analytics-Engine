# EDP Fruit Scanner — Desktop App

## Setup (ek baar)

```bash
cd edp_app
pip install -r requirements.txt
```

## Run

```bash
python backend.py
```

Browser automatically: http://localhost:5000

---

## Folder Structure

```
edp_app/
├── backend.py          ← Flask server (run this)
├── requirements.txt
├── apples.csv          ← ML training data (from EDA folder)
└── static/
    └── index.html      ← Frontend (served by Flask)
```

---

## Arduino Setup

Use `AS7265x_Logger/AS7265x_Logger.ino` from the scanner branch.
Upload to Arduino Uno. Sensor connects via I2C:
  SDA → A4, SCL → A5, VCC → 3.3V, GND → GND

## Flow

```
AS7265x ──I2C──► Arduino ──USB──► backend.py ──► browser
                 (sends CSV          (Flask,          (localhost:5000)
                  on READ cmd)        ML model)
```

---

## Endpoints (backend)

| Route | Description |
|-------|-------------|
| `GET /api/ports` | List available serial ports |
| `POST /api/connect` | Connect to serial port |
| `GET /api/scan` | Read sensor + compute scores |
| `GET /api/demo` | Demo data (no hardware needed) |
| `GET /api/status` | Backend health check |
