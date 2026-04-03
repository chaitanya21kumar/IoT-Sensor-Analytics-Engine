# EDA - Exploratory Data Analysis for Fruit Spectral Data


## Usage

### Step 1: Combine Scan Data

Run the aggregation script to collect all individual scans into one CSV:

```bash
python csv_combine_mean.py
```

**Note:** Edit `BASE_DIR` in the script to point to your fruit scan folder.

### Step 2: Analyze & Visualize

Open `data_visualisation.ipynb` in Jupyter or VS Code and run all cells to:
- Plot spectral signatures
- Compute quality indices
- Generate final scores and verdicts

---

## Spectral Indices & Equations

### Wavelength Bands

| Band Type | Wavelengths (nm) |
|-----------|------------------|
| **VIS** (Visible) | 450, 470, 490, 510, 530, 550, 570, 590 |
| **NIR** (Near-Infrared) | 730, 760, 810, 860, 900, 940 |

### Core Indicators

| Index | Formula | Purpose |
|-------|---------|---------|
| **VIS** | $\sum_{i \in VIS} I_i$ | Total visible light intensity |
| **NIR** | $\sum_{i \in NIR} I_i$ | Total NIR intensity |
| **R_NV** | $\frac{NIR}{VIS + \epsilon}$ | NIR-to-Visible ratio |
| **R_RE** | $\frac{I_{680}}{I_{630}}$ | Red-edge ratio |
| **WRI** | $\frac{I_{940}}{I_{860}}$ | Water reflectance index |
| **σ_NIR** | $\text{std}(I_{730}, I_{760}, I_{810}, I_{860})$ | NIR variability |

---

## Quality Scoring System

### Purity Score

Measures spectral purity of the fruit:

$$P_1 = \text{clamp}\left(\frac{R_{NV}}{8}\right)$$

$$P_2 = \text{clamp}\left(1 - \frac{WRI}{0.3}\right)$$

$$P_3 = \text{clamp}\left(1 - \frac{\sigma_{NIR}}{10}\right)$$

$$\text{Purity} = 100 \times (0.4 \cdot P_1 + 0.4 \cdot P_2 + 0.2 \cdot P_3)$$

### Infection Score

Detects signs of infection/damage:

$$I_1 = \text{clamp}\left(1 - \frac{I_{940}}{40}\right)$$

$$I_2 = \text{clamp}\left(1 - \frac{R_{RE} - 1}{4}\right)$$

$$I_3 = \text{clamp}\left(1 - \frac{I_{860}}{50}\right)$$

$$\text{Infection} = 100 \times (0.5 \cdot I_1 + 0.3 \cdot I_2 + 0.2 \cdot I_3)$$

### Quality Score

Overall quality assessment:

$$\text{Slope} = \frac{I_{860} - I_{730}}{860 - 730}$$

$$Q_1 = \text{clamp}\left(\frac{\text{Slope}}{0.2}\right)$$

$$Q_2 = \text{clamp}\left(1 - \frac{I_{940}}{35}\right)$$

$$Q_3 = \text{clamp}\left(\frac{R_{RE}}{5}\right)$$

$$\text{Quality} = 100 \times (0.4 \cdot Q_1 + 0.4 \cdot Q_2 + 0.2 \cdot Q_3)$$

### Final Score

Combined assessment:

$$\text{FinalScore} = 0.4 \times \text{Purity} + 0.3 \times \text{Infection} + 0.3 \times \text{Quality}$$

---

## Verdict Classification

| FinalScore | Verdict |
|------------|---------|
| ≥ 75 | **GOOD** |
| 60 – 74 | **AVERAGE** |
| < 60 | **BAD** |

---

## Requirements

```
pandas
numpy
plotly
```

Install with:
```bash
pip install pandas numpy plotly
```

