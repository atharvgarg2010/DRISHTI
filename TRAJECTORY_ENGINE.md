# Trajectory Prediction Engine

## Purpose

The **Trajectory Prediction Engine** forecasts the future movement path of detected and tracked road entities over a forward temporal horizon (e.g., $1 \dots 3$ seconds).

---

## Method: Physics-Based Kinematic Prediction

DRISHTI uses deterministic physics-based kinematic extrapolation to calculate object trajectories.

### Mathematical Formulation

Given an object with tracking ID $i$:

1. **Current Position**:
   $$P_0 = (x_{\text{current}}, y_{\text{current}})$$

2. **Previous Position** (from preceding frame history):
   $$P_{\text{prev}} = (x_{\text{previous}}, y_{\text{previous}})$$

3. **Velocity Vector Calculation**:
   $$V = \frac{P_0 - P_{\text{prev}}}{\Delta t} = (v_x, v_y)$$

4. **Future Position Projection**:
   $$P(t) = P_0 + V \cdot t$$

Where $t$ represents future time in seconds ($t \in [0.5\text{s}, 1.0\text{s}, 2.0\text{s}, 3.0\text{s}]$).

---

## Output & Representative Example

The engine produces a list of predicted spatial coordinate waypoints forming the object's predicted movement path.

### Example Case: Stray Pedestrian / Animal Crossing

- **Object**: `Person` (Tracking ID #12)
- **Current State**: Roadside ($x = 2.1\text{m}$, $y = 12.5\text{m}$)
- **Velocity Vector**: Moving laterally toward driving lane at $v_x = 1.4 \text{ m/s}$
- **Trajectory Forecast**:
  - $t = 1.0\text{s}$: $P(1.0) = (3.5\text{m}, 12.5\text{m})$ — Edge of vehicle lane
  - $t = 2.0\text{s}$: $P(2.0) = (4.9\text{m}, 12.5\text{m})$ — **Crossing center of lane in 2 seconds**
- **Trigger**: System flags trajectory path intersection with the ego-vehicle's projected driving corridor.
