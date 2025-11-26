# Digital Twin Integrity Monitor ⚛️
## Reactor Unit-01 | Thermodynamic State Space Analysis

A mission-critical SCADA-style web application demonstrating **Generative Topographic Mapping (GTM)** for industrial safety monitoring in nuclear reactor systems.

## The Problem This Solves

Traditional safety systems use **linear thresholds**:
- "Alarm if Temperature > 500°C"
- "Alarm if Pressure < 12 MPa"

But complex thermodynamic systems have **non-linear correlations**:
- High temperature might be safe if pressure is high
- But dangerous if pressure is low
- Individual parameters look normal, but their combination is physically impossible

**GTM learns the "Safe Operating Manifold"** - the multi-dimensional surface representing all valid thermodynamic states.

## The Demo Pitch

When you run this application and click **"INJECT SENSOR FAULT"**:

1. Red dots appear in the 3D visualization
2. These points have:
   - Temperature: 650°C (within normal range ✓)
   - Pressure: 11 MPa (within normal range ✓)
   - Neutron Flux: 6×10¹³ (within normal range ✓)

3. **But GTM detects them as anomalies** because:
   - At 650°C, the pressure MUST be ~18 MPa (based on learned correlations)
   - This combination violates thermodynamic constraints
   - Linear thresholds would miss this completely

4. The purple "Safe Operating Envelope" mesh shows the learned manifold
5. Points off the manifold are flagged as:
   - Sensor drift
   - Cyber attacks
   - Physical impossibilities

## Quick Start

```bash
# Run the setup script (creates venv and installs dependencies)
bash setup_and_run.sh
```

Then open: **http://localhost:5000**

## Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install flask numpy scipy scikit-learn

# Run the app
python app.py
```

## Features

### Industrial SCADA Interface
- Dark cyber-industrial aesthetic
- Monospaced fonts for data readouts
- Real-time system log console
- Pulsing status indicators

### Reactor Telemetry Visualization
- **3D State Space**: Core Temperature (°C) × Coolant Pressure (MPa) × Neutron Flux
- **Safe Operating Envelope**: Purple mesh showing learned manifold
- **2D Safety Map**: Latent space projection
- **Likelihood Distribution**: Histogram with anomaly threshold

### Fault Injection System
Three types of simulated faults:
1. **High Temp + Low Pressure**: Dangerous correlation violation
2. **Low Temp + High Flux**: Sensor drift simulation
3. **Random Outliers**: Cyber attack simulation

### Controls
- **Grid Resolution (K)**: Manifold detail (5-20)
- **RBF Centers (M)**: Model complexity (3-10)
- **RBF Width (σ)**: Smoothness (0.1-1.0)
- **Anomaly Threshold**: Detection sensitivity (90-99%)

## The Mathematics

GTM uses the **EM Algorithm** to learn:

```
P(X|θ) = Σ P(x|z,W,β) P(z)
```

Where:
- **X**: Observed reactor telemetry (Temp, Pressure, Flux)
- **z**: Latent coordinates on the 2D manifold
- **W**: Mapping from latent space to data space via RBFs
- **β**: Precision parameter (inverse noise)

This gives us:
1. **Generative Model**: Can sample valid states
2. **Probability Density**: Can compute P(x) for any state
3. **Anomaly Detection**: Low P(x) = physically implausible

## Why GTM > Linear Thresholds

| Method | Can Detect Correlation Violations | Probabilistic | Interpretable |
|--------|-----------------------------------|---------------|---------------|
| Linear Thresholds | ❌ | ❌ | ✓ |
| t-SNE | ❌ | ❌ | ❌ |
| UMAP | ❌ | ❌ | ❌ |
| **GTM** | **✓** | **✓** | **✓** |

## Use Cases

- Nuclear reactor safety monitoring
- Chemical plant process control
- Aircraft engine diagnostics
- Medical device anomaly detection
- Any system with complex multi-parameter correlations

## The Winning Argument

> "Sir, notice these red dots. Their temperature is 650°C—normal. Their pressure is 11 MPa—normal. BUT, the GTM manifold shows that at 650°C, pressure must be 18 MPa based on thermodynamic laws. A linear model would accept this data; GTM rejects it as a physical impossibility. **This is why GTM saves the reactor.**"

---

Built with Flask, NumPy, Plotly.js, and Tailwind CSS.

**Status**: OPERATIONAL ✓
# GTM
