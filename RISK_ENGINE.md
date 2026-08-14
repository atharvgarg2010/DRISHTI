# Risk Calculation Engine

## Overview

The **DRISHTI Risk Engine** evaluates multi-factor safety metrics to convert raw perception and trajectory outputs into a unified, calibrated **Risk Score (0 – 100%)**.

---

## Risk Factors

The risk calculation incorporates four primary operational factors:

### 1. Object Danger (Severity Weight)
Weights reflect human vulnerability and unpredictable movement dynamics:
- `Person`: **10**
- `Animal`: **9** (stray dogs, cattle)
- `Motorcycle`: **9**
- `Vehicle`: **8**
- `Bicycle`: **7**
- `Static Obstacle`: **5**

### 2. Trajectory Interaction (Collision Probability)
Determines whether the predicted path of the detected object intersects with the vehicle's driving lane:
- **Direct Path Intersection**: **1.0** (high collision risk)
- **Near Lane Boundary**: **0.5** (potential entry)
- **Parallel / Diverging Path**: **0.1** (low collision risk)

### 3. Visibility Factor
Adjusts risk based on environmental clarity and atmospheric lighting:
- **Clear Visibility**: **1.0**
- **Low Visibility** (Fog, Night, Heavy Rain): **1.5**

### 4. Vehicle Speed Factor
Scales with current vehicle velocity (higher speeds reduce available driver reaction time):
- Speed $\le 30 \text{ km/h}$: **1.0**
- Speed $30 - 60 \text{ km/h}$: **1.3**
- Speed $> 60 \text{ km/h}$: **1.6**

---

## Mathematical Formula

$$\text{Risk Score} = \text{Object Severity} \times \text{Trajectory Factor} \times \text{Visibility Factor} \times \text{Speed Factor}$$

*(Normalized to a percentile scale of $0\% \dots 100\%$)*

---

## Decision Output Tiers

The calculated Risk Score triggers one of three driver recommendation states:

| Risk Score Range | State Classification | Visual Indicator | Driver Recommendation & Action |
| :--- | :--- | :--- | :--- |
| **0 – 30%** | **SAFE** | Green | Path clear. Maintain normal driving. |
| **30 – 70%** | **CAUTION / SLOW DOWN** | Amber / Yellow | Potential hazard detected ahead. Reduce speed. |
| **70 – 100%** | **BRAKE WARNING** | Red (Flashing) | Immediate collision hazard. Apply brakes immediately. |
