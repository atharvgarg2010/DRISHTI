# Current Prototype Limitations

## System Boundaries

The current DRISHTI system is designed as a **decision-support demonstration prototype**.

---

## What DRISHTI Does NOT Do

To maintain safety boundaries and realistic operational expectations, the current prototype explicitly **does NOT**:

- **Control vehicle brakes or steering**: DRISHTI provides visual/audible recommendations only; it does not issue direct actuation commands to the vehicle's electronic control unit (ECU).
- **Replace existing ADAS or driver responsibility**: It functions as an intelligent co-pilot; the human driver retains ultimate legal and operational responsibility.
- **Guarantee 100% collision prediction**: Mathematical trajectory forecasts are probabilistic approximations based on current kinematics.
- **Measure exact physical 3D distance**: Distance estimates in the current prototype are derived from monocular camera bounding box perspective metrics rather than direct range-finding hardware.

---

## Future Improvements & Research Roadmap

To evolve from a decision-support prototype into a production-grade safety platform, future iterations will implement:

1. **CAN Bus Integration**: Direct connection to vehicle OBD-II / CAN interfaces for accurate real-time speed, brake pressure, and steering angle telemetry.
2. **Monocular Depth Estimation & Stereo Vision**: Deep learning depth estimation models (e.g., Depth Anything / MiDaS) for metric distance extraction.
3. **LiDAR & Radar Sensor Fusion**: Fusing camera vision with LiDAR point clouds to ensure robust operation in dense fog and total darkness.
4. **Indian Road Dataset Fine-Tuning**: Custom dataset annotation and model training for specific regional hazards (auto-rickshaws, unlit tractor-trailers, native stray animal species).
5. **Connected Vehicle Network (V2X)**: Inter-vehicle (V2V) and vehicle-to-infrastructure (V2I) communication sharing hazard warnings around blind corners.
