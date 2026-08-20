import numpy as np
import matplotlib.pyplot as plt
import csv
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset


# Read Proportional Control Data
# Set 2
P_csv = 'ControlComparison/DynamicTests/Set2/P_set2/stepInput_PControl.csv'
Adaptive_csv = 'ControlComparison/DynamicTests/Set2/Adapt_set2/stepInput_AdaptiveControl.csv'
MPC_csv = 'ControlComparison/DynamicTests/mpc_traj_10/stepInput_mpc.csv'

# Data structure: [time (t), pressure reference (pref), pressure measurement (pmes), compressor input (uc), valve input (uv), current measurement (I)]
p_t = []
p_ref = []
p_pmes = []
p_uc = []
p_uv = []
p_I = []


adapt_t = []
adapt_ref = []
adapt_pmes = []
adapt_uc = []
adapt_uv = []
adapt_I = []
adapt_pm = []
adapt_pmdot = []

mpc_t = []
mpc_ref = []
mpc_pmes = []
mpc_u = []
mpc_I = []

with open(P_csv, 'r') as csvfile:
    reader = csv.reader(csvfile)
    next(reader)  # Skip header
    for row in reader:
        p_t.append(float(row[0]))
        p_ref.append(float(row[1]))
        p_pmes.append(float(row[2]))
        p_uc.append(float(row[3]))
        p_uv.append(float(row[4]))
        p_I.append(float(row[5]))
    p_t = np.array(p_t)/1000  # Convert to seconds
    p_ref = np.array(p_ref)
    p_pmes = np.array(p_pmes)
    p_uc = np.array(p_uc)
    p_uv = np.array(p_uv)
    p_I = np.array(p_I)


with open(Adaptive_csv, 'r') as csvfile:
    reader = csv.reader(csvfile)
    next(reader)  # Skip header
    for row in reader:
        adapt_t.append(float(row[0]))
        adapt_ref.append(float(row[1]))
        adapt_pmes.append(float(row[2]))
        adapt_uc.append(float(row[3]))
        adapt_uv.append(float(row[4]))
        adapt_I.append(float(row[5]))
        adapt_pm.append(float(row[6]))
        adapt_pmdot.append(float(row[7]))
    adapt_t = np.array(adapt_t)/1000  # Convert to seconds
    adapt_ref = np.array(adapt_ref)
    adapt_pmes = np.array(adapt_pmes)
    adapt_uc = np.array(adapt_uc)
    adapt_uv = np.array(adapt_uv)
    adapt_I = np.array(adapt_I)
    adapt_pm = np.array(adapt_pm)
    adapt_pmdot = np.array(adapt_pmdot)

with open(MPC_csv, 'r') as csvfile:
    reader = csv.reader(csvfile)
    next(reader)  # Skip header
    for row in reader:
        mpc_t.append(float(row[0]))
        mpc_ref.append(float(row[1]))
        mpc_pmes.append(float(row[2]))
        mpc_u.append(float(row[3]))
        mpc_I.append(float(row[4]))
    mpc_t = np.array(mpc_t)
    mpc_ref = np.array(mpc_ref)
    mpc_pmes = np.array(mpc_pmes)
    mpc_u = np.array(mpc_u)
    mpc_I = np.array(mpc_I)

# Subtract the baseline current
p_I = p_I - np.min(p_I)
adapt_I = adapt_I - np.min(adapt_I)
mpc_I = mpc_I - np.min(mpc_I)

# Split mpc_u : mpc_uc = mpc_u when mpc_u is positive, otherwise mpc_uc = 0
# mpc_uv = mpc_u when mpc_u is negative, otherwise mpc_uv = 0
mpc_uc = np.where(mpc_u > 0, mpc_u, 0)
mpc_uv = np.where(mpc_u < 0, mpc_u, 0)*(-1)

# Plot pref and pmes for all control methods in subplots
# Combined plot for all controllers: reference and measurement
fig, ax = plt.subplots(figsize=(12, 6))

# Reference signals (same for all controllers)
ax.plot(p_t, p_ref, '--', color='black', label='Reference')

# Measurement signals (solid lines)
ax.plot(p_t, p_pmes, '-', color='tab:blue', label='P Control')
ax.plot(adapt_t, adapt_pmes, '-', color='tab:green', label='ANL Control')
ax.plot(mpc_t, mpc_pmes, '-', color='tab:red', label='Adaptive MPC')

ax.set_title('Step Response Comparison')
ax.set_ylabel('Pressure (kPa)')
ax.set_xlabel('Time (s)')
ax.legend()
ax.grid()
plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_allControllers_pressure.png', dpi=300)
plt.show()


# Plot compressor input for all control methods
# Proportional Control Inputs
fig, axs = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

# Compressor Input
axs[0].plot(p_t, p_uc, color='blue')
axs[0].set_title('Compressor Input with Proportional Control')
axs[0].set_ylabel('Compressor Input (Ratio: 0.0 - 1.0)')
axs[0].grid()

# Valve Input
axs[1].plot(p_t, p_uv, color='lightblue')
axs[1].set_title('Valve Input with Proportional Control')
axs[1].set_ylabel('Valve Input (Ratio: 0.0 - 1.0)')
axs[1].set_xlabel('Time (s)')
axs[1].grid()

plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_PControl_inputs.png', dpi=300)
plt.show()

# Adaptive Control Inputs
fig, axs = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

# Compressor Input
axs[0].plot(adapt_t, adapt_uc, color='green')
axs[0].set_title('Compressor Input with Adaptive Control')
axs[0].set_ylabel('Compressor Input (Ratio: 0.0 - 1.0)')
axs[0].grid()

# Valve Input
axs[1].plot(adapt_t, adapt_uv, color='lightgreen')
axs[1].set_title('Valve Input with Adaptive Control')
axs[1].set_ylabel('Valve Input (Ratio: 0.0 - 1.0)')
axs[1].set_xlabel('Time (s)')
axs[1].grid()

plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_AdaptiveControl_inputs.png', dpi=300)
plt.show()

# MPC Control Inputs - Compressor and Valve in separate subplots
fig, axs = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

# Compressor Input
axs[0].plot(mpc_t, mpc_uc, color='red')
axs[0].set_title('Compressor Input with Adaptive MPC')
axs[0].set_ylabel('Compressor Input (Ratio: 0.0 - 1.0)')
axs[0].grid()

# Valve Input
axs[1].plot(mpc_t, mpc_uv, color='orange')
axs[1].set_title('Valve Input with Adaptive MPC')
axs[1].set_ylabel('Valve Input (Ratio: 0.0 - 1.0)')
axs[1].set_xlabel('Time (s)')
axs[1].grid()

plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_MPC_inputs.png', dpi=300)
plt.show()


# Plot current measurement for all control methods
# Proportional Control Current Measurement
plt.figure(figsize=(10, 5))
plt.plot(p_t, p_I, color='blue')
plt.title('Supply Current Measurement with Proportional Control')
plt.xlabel('Time (s)')
plt.ylabel('Current (mA)')
plt.grid()
plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_PControl_currentMeasurement.png', dpi=300)
plt.show()

# Adaptive Control Current Measurement
plt.figure(figsize=(10, 5))
plt.plot(adapt_t, adapt_I, color='green')
plt.title('Supply Current Measurement with Adaptive Nonlinear Control')
plt.xlabel('Time (s)')
plt.ylabel('Current (mA)')
plt.grid()
plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_AdaptiveControl_currentMeasurement.png', dpi=300)
plt.show()

# Model Predictive Control Current Measurement
plt.figure(figsize=(10, 5))
plt.plot(mpc_t, mpc_I, color='red')
plt.title('Supply Current Measurement with Adaptive MPC')
plt.xlabel('Time (s)')
plt.ylabel('Current (mA)')
plt.grid()
plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_MPC_currentMeasurement.png', dpi=300)
plt.show()

import numpy as np

def analyze_segment_rising(t, ref, meas, start_time, end_time):
    # Segment indices
    start_idx = np.where(t > start_time)[0][0] 
    end_idx = np.where(t < end_time)[0][-1]

    t_segment = t[start_idx:end_idx+1]
    ref_segment = ref[start_idx:end_idx+1]
    meas_segment = meas[start_idx:end_idx+1]

    # Initial and steady-state values
    init_val = meas_segment[0]  # first value
    ss_meas  = np.mean(meas_segment[int(0.9*len(meas_segment)):])   # avg of last 10%
    ss_ref   = ref_segment[-1]  # last value

    # Steady-state error
    steady_state_error = np.abs(ss_ref - ss_meas)

    # Thresholds for rise time (10%–90% of step)
    step_size = ss_meas - init_val
    ten_val = init_val + 0.1 * step_size
    ninety_val = init_val + 0.9 * step_size

    try:
        t_10_idx = np.where(meas_segment >= ten_val)[0][0]
        t_90_idx = np.where(meas_segment >= ninety_val)[0][0]
        rise_time = t_segment[t_90_idx] - t_segment[t_10_idx]
    except IndexError:
        rise_time = np.nan

    # Overshoot (as an absolute value)
    peak_value = np.max(meas_segment)
    overshoot = np.abs((peak_value - ss_meas)) # To avoid devision by zero
    return rise_time, overshoot, steady_state_error


def analyze_segment_falling(t, ref, meas, start_time, end_time):
    # Segment indices
    start_idx = np.where(t >= start_time)[0][0]
    end_idx = np.where(t <= end_time)[0][-1]

    t_segment = t[start_idx:end_idx+1]
    ref_segment = ref[start_idx:end_idx+1]
    meas_segment = meas[start_idx:end_idx+1]

    # Initial and steady-state values
    init_val = np.mean(meas_segment[:int(0.05*len(meas_segment))])  # avg of first 5%
    ss_meas  = np.mean(meas_segment[int(0.9*len(meas_segment)):])   # avg of last 10%
    ss_ref   = np.mean(ref_segment[int(0.9*len(ref_segment)):])     # for error

    # Steady-state error
    steady_state_error = np.abs(ss_ref - ss_meas)

    # Thresholds for fall time (90%–10% of step)
    step_size = init_val - ss_meas
    ninety_val = ss_meas + 0.9 * step_size
    ten_val    = ss_meas + 0.1 * step_size

    try:
        t_90_idx = np.where(meas_segment <= ninety_val)[0][0]
        t_10_idx = np.where(meas_segment <= ten_val)[0][0]
        fall_time = t_segment[t_10_idx] - t_segment[t_90_idx]
    except IndexError:
        fall_time = np.nan

    # Undershoot (as an absolute value)
    min_value = np.min(meas_segment)
    undershoot = np.abs((ss_meas - min_value)) # To avoid devision by zero

    return fall_time, undershoot, steady_state_error



# First Segment: between 10 and 20 seconds (Step up from 0 to 40kPa)
start_time = 10
end_time = 20

p_rise, p_overshoot, p_sse = analyze_segment_rising(p_t, p_ref, p_pmes, start_time, end_time)
adapt_rise, adapt_overshoot, adapt_sse = analyze_segment_rising(adapt_t, adapt_ref, adapt_pmes, start_time, end_time)
mpc_rise, mpc_overshoot, mpc_sse = analyze_segment_rising(mpc_t, mpc_ref, mpc_pmes, start_time, end_time)

print("Performance Metrics for Step Response (10s to 20s):")
print(f"P Control: Rise Time = {p_rise:.2f}s, Overshoot = {p_overshoot:.2f}%, Steady-State Error = {p_sse:.2f} kPa")
print(f"Adaptive Control: Rise Time = {adapt_rise:.2f}s, Overshoot = {adapt_overshoot:.2f}%, Steady-State Error = {adapt_sse:.2f} kPa")
print(f"MPC: Rise Time = {mpc_rise:.2f}s, Overshoot = {mpc_overshoot:.2f}%, Steady-State Error = {mpc_sse:.2f} kPa")    



## Second Segment: between 20 and 30 seconds (Step down from 40 to 20kPa)
start_time = 20
end_time = 30
p_rise, p_overshoot, p_sse = analyze_segment_falling(p_t, p_ref, p_pmes, start_time, end_time)
adapt_rise, adapt_overshoot, adapt_sse = analyze_segment_falling(adapt_t, adapt_ref, adapt_pmes, start_time, end_time)
mpc_rise, mpc_overshoot, mpc_sse = analyze_segment_falling(mpc_t, mpc_ref, mpc_pmes, start_time, end_time)
print("\nPerformance Metrics for Step Response (20s to 30s):")
print(f"P Control: Rise Time = {p_rise:.2f}s, Undershoot = {p_overshoot:.2f}%, Steady-State Error = {p_sse:.2f} kPa")
print(f"Adaptive Control: Rise Time = {adapt_rise:.2f}s, Undershoot = {adapt_overshoot:.2f}%, Steady-State Error = {adapt_sse:.2f} kPa")
print(f"MPC: Rise Time = {mpc_rise:.2f}s, Undershoot = {mpc_overshoot:.2f}%, Steady-State Error = {mpc_sse:.2f} kPa")


# Third Segment: between 30 and 40 seconds (Step up from 20 to 40kPa)
start_time = 30
end_time = 40
p_rise, p_overshoot, p_sse = analyze_segment_rising(p_t, p_ref, p_pmes, start_time, end_time)
adapt_rise, adapt_overshoot, adapt_sse = analyze_segment_rising(adapt_t, adapt_ref, adapt_pmes, start_time, end_time)
mpc_rise, mpc_overshoot, mpc_sse = analyze_segment_rising(mpc_t, mpc_ref, mpc_pmes, start_time, end_time)
print("\nPerformance Metrics for Step Response (30s to 40s):")
print(f"P Control: Rise Time = {p_rise:.2f}s, Overshoot = {p_overshoot:.2f}%, Steady-State Error = {p_sse:.2f} kPa")
print(f"Adaptive Control: Rise Time = {adapt_rise:.2f}s, Overshoot = {adapt_overshoot:.2f}%, Steady-State Error = {adapt_sse:.2f} kPa")
print(f"MPC: Rise Time = {mpc_rise:.2f}s, Overshoot = {mpc_overshoot:.2f}%, Steady-State Error = {mpc_sse:.2f} kPa")

# Fourth Segment: between 40 and 50 seconds (Step down from 40 to 0kPa)
start_time = 40
end_time = 50
p_rise, p_overshoot, p_sse = analyze_segment_falling(p_t, p_ref, p_pmes, start_time, end_time)
adapt_rise, adapt_overshoot, adapt_sse = analyze_segment_falling(adapt_t, adapt_ref, adapt_pmes, start_time, end_time)
mpc_rise, mpc_overshoot, mpc_sse = analyze_segment_falling(mpc_t, mpc_ref, mpc_pmes, start_time, end_time)
print("\nPerformance Metrics for Step Response (40s to 60s):")
print(f"P Control: Rise Time = {p_rise:.2f}s, Undershoot = {p_overshoot:.2f}, Steady-State Error = {p_sse:.2f} kPa")
print(f"Adaptive Control: Rise Time = {adapt_rise:.2f}s, Undershoot = {adapt_overshoot:.2f}, Steady-State Error = {adapt_sse:.2f} kPa")
print(f"MPC: Rise Time = {mpc_rise:.2f}s, Undershoot = {mpc_overshoot:.2f}, Steady-State Error = {mpc_sse:.2f} kPa")


# Power consumption comparison: operating on 12V supply
P_power = p_I * 12 / 1000  # Power in Watts (I in mA)
adapt_power = adapt_I * 12 / 1000
mpc_power = mpc_I * 12 / 1000

# Total energy consumption over the test duration (integrate power over time)
P_energy = np.trapz(P_power, p_t)  # Energy in Joules
adapt_energy = np.trapz(adapt_power, adapt_t)  # Energy in Joules
mpc_energy = np.trapz(mpc_power, mpc_t)  # Energy in Joules

# RMS current
P_rms_current = np.sqrt(np.mean(p_I**2))
adapt_rms_current = np.sqrt(np.mean(adapt_I**2))
mpc_rms_current = np.sqrt(np.mean(mpc_I**2))

# Average current
P_avg_current = np.mean(p_I)
adapt_avg_current = np.mean(adapt_I)
mpc_avg_current = np.mean(mpc_I)

# Max current
P_max_current = np.max(p_I)
adapt_max_current = np.max(adapt_I)
mpc_max_current = np.max(mpc_I)

# Median
P_med_current = np.median(p_I)
adapt_med_current = np.median(adapt_I)
mpc_med_current = np.median(mpc_I)

print("\nEnergy Consumption and Current Metrics:")
print(f"P Control: Total Energy = {P_energy:.2f} J, RMS Current = {P_rms_current:.2f} mA, Average Current = {P_avg_current:.2f} mA, Max Current = {P_max_current:.2f} mA")
print(f"Adaptive Control: Total Energy = {adapt_energy:.2f} J, RMS Current = {adapt_rms_current:.2f} mA, Average Current = {adapt_avg_current:.2f} mA, Max Current = {adapt_max_current:.2f} mA")
print(f"MPC: Total Energy = {mpc_energy:.2f} J, RMS Current = {mpc_rms_current:.2f} mA, Average Current = {mpc_avg_current:.2f} mA, max Current = {mpc_max_current:.2f} mA")
print(f"P Control: Median Current = {P_med_current:.2f} mA")
print(f"Adaptive Control: Median Current = {adapt_med_current:.2f} mA")
print(f"MPC: Median Current = {mpc_med_current:.2f} mA")

# Combined Current Measurement Plot for all controllers
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(p_t, p_I, label='P Control Current Measurement', color='tab:blue')
ax.plot(adapt_t, adapt_I, label='Adaptive Control Current Measurement', color='tab:green')
ax.plot(mpc_t, mpc_I, label='MPC Current Measurement', color='tab:red')
ax.set_title('Step Response Comparison: Current Measurement')
ax.set_ylabel('Current (mA)')
ax.set_xlabel('Time (s)')
ax.legend(loc='upper right')
ax.grid()
plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/stepInput_allControllers_currentMeasurement.png', dpi=300)
plt.show()