# Battery State-of-Charge (SOC) Estimation in Python

**Author:** Muhammad Noor ul Hassan Shah
**Degree:** BSc Electrical Engineering, Mirpur University of Science and Technology (MUST)
**Project type:** Self-directed learning project, December 2026

## Objective

To simulate a lithium-ion battery pack in Python and estimate its state of charge (SOC) during charging and discharging, using the coulomb counting method combined with a simple open-circuit voltage model.

## Method

The simulation runs for 3 hours with a 10-second time step. The current profile has four phases: discharge at 20 A for 1 hour, rest for 30 minutes, charge at 15 A for 1 hour, then discharge at 10 A for 30 minutes.

SOC is estimated by coulomb counting, which integrates the current over time:

```
SOC(t) = SOC(0) - (1 / Capacity) x integral of I dt
```

Charge in ampere-hours equals current in amperes multiplied by time in hours. Discharge current is taken as positive, so SOC falls during discharge and rises during charging.

Open-circuit voltage (OCV) is obtained from a simple OCV-SOC lookup curve with linear interpolation. Terminal voltage then includes the voltage drop across the battery internal resistance:

```
V_terminal = OCV - I x R_internal
```

## Parameters

| Parameter | Value |
| --- | --- |
| Battery capacity | 50 Ah |
| Initial SOC | 90% |
| Internal resistance | 0.05 ohm |
| Simulation duration | 3 hours |
| Time step | 10 seconds |
| Discharge current, phase 1 | 20 A for 1 hour |
| Rest period | 0 A for 30 minutes |
| Charge current | 15 A for 1 hour |
| Discharge current, phase 2 | 10 A for 30 minutes |
| OCV range | 36.0 V at 0% SOC to 50.4 V at 100% SOC |

## How to run

```bash
pip install numpy matplotlib
python battery_soc_estimation.py
```

Or install from the requirements file:

```bash
pip install -r requirements.txt
python battery_soc_estimation.py
```

The program prints a summary and saves three plots: `soc_vs_time.png`, `voltage_vs_time.png` and `current_profile.png`.

## Results
- Final SOC: 69.9%
- Minimum SOC: 50.0%
- Capacity doubled to 100 Ah: final SOC 80.0%, minimum SOC 70.0%, because each ampere-hour is 1% of capacity instead of 2%, so SOC fell half as fast.
- Initial SOC lowered to 60%: final SOC 39.9%, minimum SOC 20.0%, showing coulomb counting needs an accurate starting SOC.
- First discharge raised to 30 A: final SOC 49.9%, minimum SOC 30.0%, because extra 10 Ah was removed.

## Limitations

- Coulomb counting drifts over time because small current measurement errors accumulate in the integral, and it needs an accurate initial SOC.
- The OCV-SOC curve is a simple fixed lookup; a real battery curve depends on cell chemistry and condition.
- Temperature effects and battery ageing are not modelled.
- Internal resistance is treated as constant, while in reality it varies with SOC, temperature and age.

## Future work

- Combine coulomb counting with OCV correction or a Kalman filter to reduce drift.
- Add temperature and ageing effects.
- Extend the model to state-of-health (SOH) estimation.
- Validate against measured charge and discharge data.
