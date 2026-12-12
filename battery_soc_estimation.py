"""
Battery State-of-Charge (SOC) Estimation in Python
====================================================

Author: Muhammad Noor ul Hassan Shah
Self-directed learning project, December 2026.

What this program does
----------------------
1. Simulates a lithium-ion battery pack over a charge / discharge profile.
2. Estimates state of charge (SOC) by coulomb counting: SOC changes in
   proportion to the charge that flows in or out of the battery.
3. Models open-circuit voltage (OCV) as a function of SOC using a simple
   lookup curve.
4. Models terminal voltage including the voltage drop across the battery's
   internal resistance:  V_terminal = OCV - I * R_internal
   (discharge current is positive, so terminal voltage falls under load).
5. Saves three plots as PNG files and prints a short summary.

Sign convention
---------------
- Positive current  = discharging (charge leaving the battery, SOC falls)
- Negative current  = charging    (charge entering the battery, SOC rises)

Only numpy and matplotlib are required. No data is downloaded; the current
profile is generated inside the program, so every run gives the same result.
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")  # save plots to files instead of opening a window
import matplotlib.pyplot as plt


# ----------------------------------------------------------------------
# 1. Battery and simulation parameters  <-- TRY CHANGING THESE VALUES
# ----------------------------------------------------------------------
CAPACITY_AH = 50.0          # battery pack capacity in ampere-hours (Ah)
INITIAL_SOC = 0.90          # starting SOC as a fraction (0.90 = 90%)
INTERNAL_RESISTANCE = 0.05  # internal resistance in ohms
TIME_STEP_S = 10            # simulation time step in seconds

# Simple open-circuit voltage curve for a lithium-ion pack.
# Each pair is (SOC fraction, OCV in volts). Voltage rises with SOC and
# is fairly flat in the middle, which is typical of lithium-ion cells.
OCV_SOC_POINTS = np.array([0.00, 0.10, 0.20, 0.40, 0.60, 0.80, 0.90, 1.00])
OCV_VOLTAGE_POINTS = np.array([36.0, 38.5, 40.0, 42.0, 44.0, 46.5, 48.0, 50.4])


def current_profile(time_h):
    """
    Return the battery current (amps) at each time point.

    The profile has four phases:
      0.0 - 1.0 h : discharge at 20 A   (load running)
      1.0 - 1.5 h : rest at 0 A         (no load, no charging)
      1.5 - 2.5 h : charge at -15 A     (negative = charging)
      2.5 - 3.0 h : discharge at 10 A   (lighter load)
    """
    current = np.zeros_like(time_h)
    current[(time_h >= 0.0) & (time_h < 1.0)] = 20.0
    current[(time_h >= 1.0) & (time_h < 1.5)] = 0.0
    current[(time_h >= 1.5) & (time_h < 2.5)] = -15.0
    current[(time_h >= 2.5) & (time_h <= 3.0)] = 10.0
    return current


def open_circuit_voltage(soc):
    """Look up OCV (volts) for a given SOC using linear interpolation."""
    return np.interp(soc, OCV_SOC_POINTS, OCV_VOLTAGE_POINTS)


def main():
    # ------------------------------------------------------------------
    # 2. Build the time axis and current profile
    # ------------------------------------------------------------------
    duration_h = 3.0
    num_steps = int(duration_h * 3600 / TIME_STEP_S) + 1
    time_s = np.linspace(0, duration_h * 3600, num_steps)
    time_h = time_s / 3600.0
    current = current_profile(time_h)

    # ------------------------------------------------------------------
    # 3. Coulomb counting: integrate current to track SOC
    #
    #    SOC(t) = SOC(0) - (1 / Capacity) * integral of I dt
    #
    #    Charge in ampere-hours = current (A) x time (hours).
    #    Discharge current is positive, so SOC decreases.
    # ------------------------------------------------------------------
    dt_h = TIME_STEP_S / 3600.0  # time step in hours
    charge_removed_ah = np.cumsum(current) * dt_h
    soc = INITIAL_SOC - charge_removed_ah / CAPACITY_AH
    soc = np.clip(soc, 0.0, 1.0)  # SOC cannot go below 0% or above 100%

    # ------------------------------------------------------------------
    # 4. Voltages: OCV from the SOC curve, then terminal voltage
    #    V_terminal = OCV - I * R_internal
    # ------------------------------------------------------------------
    ocv = open_circuit_voltage(soc)
    terminal_voltage = ocv - current * INTERNAL_RESISTANCE

    # ------------------------------------------------------------------
    # 5. Print a summary
    # ------------------------------------------------------------------
    print("Battery SOC estimation simulation")
    print("---------------------------------")
    print(f"Capacity:            {CAPACITY_AH:.1f} Ah")
    print(f"Initial SOC:         {INITIAL_SOC * 100:.1f} %")
    print(f"Final SOC:           {soc[-1] * 100:.1f} %")
    print(f"Minimum SOC:         {soc.min() * 100:.1f} %")
    print(f"Charge removed:      {charge_removed_ah[-1]:.2f} Ah (net)")
    print(f"Terminal voltage:    {terminal_voltage[0]:.2f} V at start, "
          f"{terminal_voltage[-1]:.2f} V at end")

    # ------------------------------------------------------------------
    # 6. Save plots
    # ------------------------------------------------------------------
    plt.figure(figsize=(8, 4.5))
    plt.plot(time_h, soc * 100, color="tab:blue", linewidth=2)
    plt.xlabel("Time (hours)")
    plt.ylabel("State of charge (%)")
    plt.title("Battery SOC vs Time (coulomb counting)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("soc_vs_time.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 4.5))
    plt.plot(time_h, terminal_voltage, color="tab:orange", linewidth=2,
             label="Terminal voltage")
    plt.plot(time_h, ocv, color="tab:gray", linestyle="--", linewidth=1.5,
             label="Open-circuit voltage")
    plt.xlabel("Time (hours)")
    plt.ylabel("Voltage (V)")
    plt.title("Battery Voltage vs Time")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("voltage_vs_time.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 4.5))
    plt.plot(time_h, current, color="tab:green", linewidth=2)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.xlabel("Time (hours)")
    plt.ylabel("Current (A)")
    plt.title("Current Profile (+ discharge, - charge)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("current_profile.png", dpi=150)
    plt.close()

    print("\nPlots saved: soc_vs_time.png, voltage_vs_time.png, "
          "current_profile.png")


if __name__ == "__main__":
    main()
