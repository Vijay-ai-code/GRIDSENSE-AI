# GridSense AI: System Limitations & Scientific Scope

> **Academic Prototype & Proof-of-Concept Boundary Document**  
> This document provides an honest, rigorous specification of the system boundaries, approximations, and explicit non-goals for GridSense AI. It serves as a defensive reference for viva examination, academic review, and engineering audit.

---

## 1. Scope & System Definition

**GridSense AI is:**
* An educational prototype and proof-of-concept demonstrating an integrated multi-tier architecture (Next.js operator console, Express API gateway, Python FastAPI machine-learning service, and domain document RAG assistant).
* A demonstration of how physical power system sensitivities (such as rotational inertia deficits, frequency droop, and net-load ramping) can be mapped into automated decision-support interfaces.

**GridSense AI is NOT:**
* A real-time Energy Management System (EMS) or Supervisory Control and Data Acquisition (SCADA) master station.
* A certified protection relay or automated Remedial Action Scheme (RAS) / Special Protection Scheme (SPS).
* A digital twin or dynamic transient stability simulator (such as PSS/E, PSCAD, or PowerWorld).
* A real-time automated grid stabilizer or closed-loop dispatch controller.

---

## 2. Machine Learning & Synthetic Target Approximations

1. **Synthetic Data Calibration**:
   * The Random Forest regressor is fitted on a synthetic dataset ($N = 300$ samples during startup, evaluated on $N = 1,000$ samples) derived from benchmark equations approximating IEEE 39-bus New England system dynamics.
   * **No live utility telemetry or historical synchrophasor/PMU data** was used to train the current model weights.
   * Evaluated metrics (e.g., test MAE: `0.0449`, RMSE: `0.0572`) assess the algorithm's convergence and capability to learn the synthetic non-linear response surface—they **do not represent real-world physical transmission grid accuracy**.

2. **Linear Regression Outperformed Random Forest (Evaluation Finding)**:
   * In reproducible benchmarks on an untouched test set ($N = 150$), **Linear Regression achieved a lower MAE ($0.0345$ vs $0.0449$) and higher category accuracy ($91.3\%$ vs $83.3\%$)** than the Random Forest Regressor.
   * **Why this occurs**: The synthetic ground-truth target function is predominantly linear in frequency deviation ($4.2 \cdot \Delta f$), voltage deviation ($3.5 \cdot \Delta V$), and ramp stress ($0.35 \cdot \text{ramp}$), with piecewise linear penalty steps for penetration ($>0.70$) and overgeneration. Because the physical relationship is near-linear, linear regression fits the continuous hyperplane with minimal variance, whereas an ensemble of axis-aligned decision tree splits produces slight quantization error along continuous gradients.
   * **Why Random Forest is Retained**: Although Linear Regression achieved superior empirical metrics on this near-linear synthetic target, Random Forest Regressor is deliberately retained in the prototype as an architectural placeholder. Real-world power grids exhibit highly non-linear physical dynamics—including generator saturation, transient rotor angle swings, bifurcation points, and non-smooth inverter ride-through trip boundaries (e.g. IEEE 1547 curve discontinuities). An ensemble of decision trees provides the non-linear hypothesis capacity required when transitioning from synthetic equations to empirical SCADA/PMU field datasets, and naturally provides tree-variance consensus for the Ensemble Agreement metric.

3. **Uncalibrated Stability Risk Score & Ensemble Agreement**:
   * The output score ($0.05 - 0.98$) is an **uncalibrated relative risk index**.
   * It is **not a frequentist event probability** and must not be interpreted as an actuarial likelihood of blackout or cascading failure.
   * The metric previously labeled "confidence" has been renamed to **Ensemble Agreement**. It is derived from the variance of individual decision tree predictions within the Random Forest ensemble ($\sigma_{\text{trees}}$), measuring tree consensus. It does not represent Bayesian posterior certainty or physical sensor measurement uncertainty.

4. **Training Domain Distribution vs. Validation Bounds**:
   * **Synthetic Training Distribution Ranges**:
     * Renewable Penetration: $[0.10, 1.20]$
     * Ramp Stress: $[0.00, 0.80]$
     * Frequency Deviation: Exponential($\beta=0.04$), 99th percentile $\approx 0.18\text{ Hz}$
     * Voltage Deviation: Exponential($\beta=0.025$), 99th percentile $\approx 0.11\text{ pu}$
   * **Validation / Physical Perimeter Bounds (Express & FastAPI schemas)**:
     * Solar & Wind Generation: $0 - 5,000\text{ MW}$
     * Load Demand: $1 - 10,000\text{ MW}$
     * Frequency: $45.0 - 65.0\text{ Hz}$
     * Voltage: $0.50 - 1.50\text{ pu}$
     * Ramp Rate: $0 - 100\%$
   * **Out-of-Distribution (OOD) Handling**: Inputs falling within physical validation bounds but exceeding the training distribution trigger an explicit `is_out_of_distribution: true` flag and operator warning advisory regarding model extrapolation variance.

---

## 3. Prototype Thresholds & Boundary Behaviors

GridSense AI classifies stability risk into four operational bands:

| Level | Prototype Range | Operational Interpretation | Limitations |
| :--- | :---: | :--- | :--- |
| `LOW` | $< 0.35$ | Nominal generation-demand equilibrium. | Baseline reserves are assumed intact. |
| `MODERATE` | $0.35 - < 0.65$ | Approaching operational alert thresholds. | Substation VAR or ramping stress is elevated. |
| `HIGH` | $0.65 - < 0.80$ | High renewable ramp or frequency droop. | Manual dispatcher intervention recommended. |
| `CRITICAL` | $\ge 0.80$ | Severe instability risk. | Elevated likelihood of under-frequency or voltage sag. |

* **Exact Boundaries**: Threshold boundaries are prototype heuristics based on typical statutory excursion criteria (e.g., $\pm 0.15\text{ Hz}$ frequency window, $\pm 0.05\text{ pu}$ voltage window). They are not universally tuned to specific regional grid codes (e.g., ENTSO-E, NERC, or ERCOT).

---

## 4. Architectural Separation & RAG Assistant Scope

1. **RAG vs. Prediction Path Separation**:
   * The RAG knowledge assistant operates on a completely decoupled pipeline (`/api/assistant/query` $\rightarrow$ `:8001`) from the numerical stability prediction engine (`/api/predictions` $\rightarrow$ `:8000`).
   * The assistant provides technical explanations grounded in curated regulatory standards (IEEE 1547-2018, NERC PRC, Duck Curve whitepapers).
   * It does not modify, override, or calculate electrical state estimates or numerical risk scores.

2. **Persistence Layer**:
   * The default installation runs in a zero-dependency **In-Memory mode**. Scenarios and prediction records persist for the duration of the server process and are cleared upon restart.
   * PostgreSQL support is architected via the Repository pattern but requires an external PostgreSQL instance with `DATABASE_URL` configured.

---

## 5. Explicit Non-Goals & Disclaimers

* **Blackout Prevention**: GridSense AI makes no claim of autonomously preventing blackouts or guaranteeing grid survival during extreme weather or physical asset loss.
* **Closed-Loop Control**: GridSense AI provides decision-support visualization only. No automated actuation, generator tripping, or breaker switching is executed.
* **Synchrophasor Telemetry**: The system does not interface with IEEE C37.118 PMU data streams or real-time substation SCADA buses.
