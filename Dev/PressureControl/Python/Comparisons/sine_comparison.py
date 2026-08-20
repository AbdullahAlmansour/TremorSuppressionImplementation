import numpy as np
import matplotlib.pyplot as plt
import csv
from scipy.signal import correlate

# Read Proportional Control Data
P_csv = 'Data/sinusoidalInput_PControl.csv'
NL_csv = 'Data/sinusoidalInput_nonlinear.csv'
MPC_csv = 'Data/sinusoidalInput_mpc3ms.csv'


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
        p_uv.append(float(row[3]))
        p_uc.append(float(row[4]))
        p_I.append(float(row[5]))
    p_t = np.array(p_t)/1000  # Convert to seconds
    p_ref = np.array(p_ref)
    p_pmes = np.array(p_pmes)
    p_uc = np.array(p_uc)
    p_uv = np.array(p_uv)
    p_I = np.array(p_I)


with open(NL_csv, 'r') as csvfile:
    reader = csv.reader(csvfile)
    next(reader)  # Skip header
    for row in reader:
        adapt_t.append(float(row[0]))
        adapt_ref.append(float(row[1]))
        adapt_pmes.append(float(row[2]))
        adapt_uv.append(float(row[3]))
        adapt_uc.append(float(row[4]))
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

p_I = p_I - np.min(p_I)
adapt_I = adapt_I - np.min(adapt_I)
mpc_I = mpc_I - np.min(mpc_I)


# Split mpc_u : mpc_uc = mpc_u when mpc_u is positive, otherwise mpc_uc = 0
# mpc_uv = mpc_u when mpc_u is negative, otherwise mpc_uv = 0
mpc_uc = np.where(mpc_u > 0, mpc_u, 0)
mpc_uv = np.where(mpc_u < 0, mpc_u, 0)*(-1)


# Consider samples after 5 seconds to avoid initial transient
mask_p = p_t >= 10
p_t = p_t[mask_p]
p_ref = p_ref[mask_p]
p_pmes = p_pmes[mask_p]
p_uc = p_uc[mask_p]
p_uv = p_uv[mask_p]
p_I = p_I[mask_p]

mask_adapt = adapt_t >= 10
adapt_t = adapt_t[mask_adapt]
adapt_ref = adapt_ref[mask_adapt]
adapt_pmes = adapt_pmes[mask_adapt]
adapt_uc = adapt_uc[mask_adapt]
adapt_uv = adapt_uv[mask_adapt]
adapt_I = adapt_I[mask_adapt]
adapt_pm = adapt_pm[mask_adapt]
adapt_pmdot = adapt_pmdot[mask_adapt]

mask_mpc = mpc_t >= 10
mpc_t = mpc_t[mask_mpc]
mpc_ref = mpc_ref[mask_mpc]
mpc_pmes = mpc_pmes[mask_mpc]
mpc_u = mpc_u[mask_mpc]
mpc_I = mpc_I[mask_mpc]
mpc_uc = mpc_uc[mask_mpc]
mpc_uv = mpc_uv[mask_mpc]




# fig, axs = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
# axs[0].plot(mpc_t, mpc_pmes, label='Measured Pressure', color='black', linestyle='-')
# axs[0].set_title('Measured Pressure over Time')
# axs[0].set_xlabel('Time (s)')
# axs[0].set_ylabel('Pressure (kPa)')
# axs[0].legend(loc='lower right')
# axs[0].grid()
# axs[1].plot(mpc_t, mpc_uc, label='Compressor Input $u_c$', color='blue')
# axs[1].plot(mpc_t, mpc_uv, label='Valve Input $u_v$', color='orange')
# axs[1].set_title('Actuator Control Inputs over Time')
# axs[1].set_xlabel('Time (s)')
# axs[1].set_ylabel('Control Input (Ratio: 0.0 - 1.0)')
# axs[1].grid()
# plt.tight_layout()
# plt.savefig('Python/Comparisons/Figures_replot/sineReference.png', dpi=300)
# plt.show()


# Plot pref and pmes for all control methods in subplots
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(p_t, p_pmes, label='P Control', color='tab:blue')
ax.plot(adapt_t, adapt_pmes, label='NL Control', color='tab:green')
ax.plot(mpc_t, mpc_pmes, label='MPC', color='tab:red')
ax.plot(p_t, p_ref, label='Reference', color='black', linestyle='--')
ax.set_title('Sinusoidal Trajectory Tracking Comparison', fontsize=16)
ax.set_xlabel('Time (s)', fontsize=14)
ax.set_ylabel('Pressure (kPa)', fontsize=14)
ax.tick_params(axis='both', which='major', labelsize=12)
ax.legend(loc='lower right', fontsize=12)
ax.grid()
plt.tight_layout()
plt.savefig('Python/Comparisons/Figures_replot/sine_comparison.png', dpi=300)
plt.show()



# Plot compressor input for all control methods
# Proportional Control Inputs
# fig, axs = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
# axs[0].plot(p_t, p_uc, color='blue')
# axs[0].set_title('Compressor Input with Proportional Control')
# axs[0].set_ylabel('Compressor Input (Ratio: 0.0 - 1.0)')
# axs[0].grid()
# axs[1].plot(p_t, p_uv, label='P Control Valve Input', color='lightblue')
# axs[1].set_title('Valve Input with Proportional Control')
# axs[1].set_xlabel('Time (s)')
# axs[1].set_ylabel('Valve Input (Ratio: 0.0 - 1.0)')
# axs[1].grid()
# plt.tight_layout()
# plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_P_inputs.png', dpi=300)
# plt.show()

plt.figure(figsize=(10, 5))
plt.plot(p_t, p_uv, label='Valve $u_v$', color='blue')
plt.plot(p_t, p_uc, label='Compressor $u_c$', color='lightblue')
plt.title('Proportional Control Actuator Inputs Over Time', fontsize=16)
plt.xlabel('Time (s)', fontsize=14)
plt.ylabel('Control Input (Ratio: 0.0 - 1.0)', fontsize=14)
plt.tick_params(axis='both', which='major', labelsize=12)
plt.legend(loc='upper right', fontsize=12)
plt.grid()
plt.tight_layout()
plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_P_inputs.png', dpi=300)
plt.show()


# Adaptive Control Inputs
# fig, axs = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
# axs[0].plot(adapt_t, adapt_uc, color='green')
# axs[0].set_title('Compressor Input with Nonlinear Controller')
# axs[0].set_ylabel('Compressor Input (Ratio: 0.0 - 1.0)')
# axs[0].grid()
# axs[1].plot(adapt_t, adapt_uv, label='Adaptive Control Valve Input', color='lightgreen')
# axs[1].set_title('Valve Input with Nonlinear Controller')
# axs[1].set_xlabel('Time (s)')
# axs[1].set_ylabel('Valve Input (Ratio: 0.0 - 1.0)')
# axs[1].grid()
# plt.tight_layout()
# plt.savefig('ControlComparison/DynamicTests/sine_comparison_Adaptive_inputs.png', dpi=300)
# plt.show()
plt.figure(figsize=(10, 5))
plt.plot(adapt_t, adapt_uv, label='Valve $u_v$', color='green')
plt.plot(adapt_t, adapt_uc, label='Compressor $u_c$', color='lightgreen')
plt.title('Nonlinear Control Actuator Inputs Over Time', fontsize=16)
plt.xlabel('Time (s)', fontsize=14)
plt.ylabel('Control Input (Ratio: 0.0 - 1.0)', fontsize=14)
plt.tick_params(axis='both', which='major', labelsize=12)
plt.legend(loc='upper right', fontsize=12)
plt.grid()
plt.tight_layout()
plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_Adaptive_inputs.png', dpi=300)
plt.show()

# MPC Inputs
# fig, axs = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
# axs[0].plot(mpc_t, mpc_uc, color='red')
# axs[0].set_title('Compressor Input with MPC')
# axs[0].set_ylabel('Compressor Input (Ratio: 0.0 - 1.0)')
# axs[0].grid()
# axs[1].plot(mpc_t, mpc_uv, label='MPC Valve Input', color='orange')
# axs[1].set_title('Valve Input with MPC')
# axs[1].set_xlabel('Time (s)')
# axs[1].set_ylabel('Valve Input (Ratio: 0.0 - 1.0)')
# axs[1].grid()
# plt.tight_layout()
# plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_MPC_inputs.png', dpi=300)
# plt.show()
plt.figure(figsize=(10, 5))
plt.plot(mpc_t, mpc_uv, label='Valve $u_v$', color='red')
plt.plot(mpc_t, mpc_uc, label='Compressor $u_c$', color='orange')
plt.title('MPC Actuator Inputs Over Time', fontsize=16)
plt.xlabel('Time (s)', fontsize=14)
plt.ylabel('Control Input (Ratio: 0.0 - 1.0)', fontsize=14)
plt.tick_params(axis='both', which='major', labelsize=12)
plt.legend(loc='upper right', fontsize=12)
plt.grid()
plt.tight_layout()
plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_MPC_inputs.png', dpi=300)
plt.show()


# # Plot current measurement for all control methods
# Proportional Control Current Measurement
plt.figure(figsize=(10, 5))
plt.plot(p_t, p_I, color='blue')
plt.title('Supply Current Measurement with Proportional Control')
plt.xlabel('Time (s)')
plt.ylabel('Current (mA)')
plt.grid()
plt.tight_layout()
plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_P_current.png', dpi=300)
plt.show()

# Adaptive Control Current Measurement
plt.figure(figsize=(10, 5))
plt.plot(adapt_t, adapt_I, color='green')
plt.title('Supply Current Measurement with Nonlinear Control')
plt.xlabel('Time (s)')
plt.ylabel('Current (mA)')
plt.grid()
plt.tight_layout()
plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_Adaptive_current.png', dpi=300)
plt.show()

# Model Predictive Control Current Measurement
plt.figure(figsize=(10, 5))
plt.plot(mpc_t, mpc_I, color='red')
plt.title('Supply Current Measurement with MPC')
plt.xlabel('Time (s)')
plt.ylabel('Current (mA)')
plt.grid()
plt.tight_layout()
plt.savefig('Python/Comparisons/Figures_replot/sine_comparison_MPC_current.png', dpi=300)
plt.show()


# Performance Metrics Calculation
# Analyse based on: Absolute Mean Error (AME), Root Mean Squared Error (RMSE), and Energy Metrics (Consumed Energy based on 12V supply and Current Measurement, RMS Current, Average Current and Max Current)

def calculate_ame_rmse(t, ref, meas):
    ame = np.mean(np.abs(ref - meas))
    rmse = np.sqrt(np.mean((ref - meas)**2))
    return ame, rmse

# Calculate AME and RMSE for each control method
P_ame, P_rmse = calculate_ame_rmse(p_t, p_ref, p_pmes)
adapt_ame, adapt_rmse = calculate_ame_rmse(adapt_t, adapt_ref, adapt_pmes)
mpc_ame, mpc_rmse = calculate_ame_rmse(mpc_t, mpc_ref, mpc_pmes)

print("Tracking Performance Metrics:")
print(f"P Control: AME = {P_ame:.3f} kPa, RMSE = {P_rmse:.3f} kPa")
print(f"Adaptive Control: AME = {adapt_ame:.3f} kPa, RMSE = {adapt_rmse:.3f} kPa")
print(f"MPC: AME = {mpc_ame:.3f} kPa, RMSE = {mpc_rmse:.3f} kPa")

# Energy Consumption and Current Metrics
def calculate_energy_current(t, I, skip_initial=0.0):
    # Skip initial transient period
    if skip_initial > 0.0:
        idx = np.where(t >= skip_initial)[0]
        t = t[idx]
        I = I[idx]
    dt = np.diff(t, prepend=t[0])
    energy = np.sum(12 * I * dt/1000)  # Convert mA to A
    rms_current = np.sqrt(np.mean(I**2))
    avg_current = np.mean(I)
    max_current = np.max(I)
    median_current = np.median(I)
    return energy, rms_current, avg_current, max_current, median_current

P_energy, P_rms_current, P_avg_current, P_max_current, P_median_current = calculate_energy_current(p_t, p_I)
adapt_energy, adapt_rms_current, adapt_avg_current, adapt_max_current, adapt_median_current = calculate_energy_current(adapt_t, adapt_I)
mpc_energy, mpc_rms_current, mpc_avg_current, mpc_max_current, mpc_median_current = calculate_energy_current(mpc_t, mpc_I, skip_initial=1.0)

print("\nEnergy and Current Metrics:")
print(f"P Control: Energy = {P_energy:.2f} J, RMS Current = {P_rms_current:.2f} mA, Avg Current = {P_avg_current:.2f} mA, Max Current = {P_max_current:.2f} mA, Median Current = {P_median_current:.2f} mA")
print(f"Adaptive Control: Energy = {adapt_energy:.2f} J, RMS Current = {adapt_rms_current:.2f} mA, Avg Current = {adapt_avg_current:.2f} mA, Max Current = {adapt_max_current:.2f} mA, Median Current = {adapt_median_current:.2f} mA")
print(f"MPC: Energy = {mpc_energy:.2f} J, RMS Current = {mpc_rms_current:.2f} mA, Avg Current = {mpc_avg_current:.2f} mA, Max Current = {mpc_max_current:.2f} mA, Median Current = {mpc_median_current:.2f} mA")


def estimate_phase_shift(t, ref, meas, freq, t_start=5.0):
    # Only use data after t_start seconds
    idx = np.where(t >= t_start)[0]
    t = t[idx]
    ref = ref[idx]
    meas = meas[idx]

    # Remove mean to avoid DC bias
    ref = ref - np.mean(ref)
    meas = meas - np.mean(meas)

    # Cross-correlation
    corr = correlate(meas, ref, mode='full')
    lags = np.arange(-len(ref)+1, len(ref))
    lag = lags[np.argmax(corr)]
    dt = np.mean(np.diff(t))
    lag_time = lag * dt

    # Phase shift in degrees
    period = 1.0 / freq
    phase_shift = (lag_time / period) * 360
    # Wrap to [-180, 180]
    phase_shift = (phase_shift + 180) % 360 - 180
    return phase_shift

# Estimate frequency from reference signal (after 5s)
def estimate_freq(t, ref, t_start=5.0):
    idx = np.where(t >= t_start)[0]
    t = t[idx]
    ref = ref[idx]
    # Find zero crossings
    zero_crossings = np.where(np.diff(np.sign(ref - np.mean(ref))))[0]
    if len(zero_crossings) < 2:
        return 1.0  # fallback
    periods = np.diff(t[zero_crossings])
    avg_period = np.mean(periods)
    return 1.0 / avg_period

# Estimate frequency for each reference
P_freq = estimate_freq(p_t, p_ref)
adapt_freq = estimate_freq(adapt_t, adapt_ref)
mpc_freq = estimate_freq(mpc_t, mpc_ref)

P_phase = estimate_phase_shift(p_t, p_ref, p_pmes, P_freq)
adapt_phase = estimate_phase_shift(adapt_t, adapt_ref, adapt_pmes, adapt_freq)
mpc_phase = estimate_phase_shift(mpc_t, mpc_ref, mpc_pmes, mpc_freq)

print("\nPhase Shift (degrees, positive means measured lags reference):")
print(f"P Control: {P_phase:.2f}°")
print(f"Adaptive Control: {adapt_phase:.2f}°")
print(f"MPC: {mpc_phase:.2f}°")

print("\nPhase Shift (radians, positive means measured lags reference):")
print(f"P Control: {np.deg2rad(P_phase):.3f} rad")
print(f"Adaptive Control: {np.deg2rad(adapt_phase):.3f} rad")
print(f"MPC: {np.deg2rad(mpc_phase):.3f} rad")
