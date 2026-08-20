import numpy as np
import matplotlib.pyplot as plt
import csv
from scipy.interpolate import interp1d

# Read Proportional Control Data
P_csv = 'ControlComparison/DynamicTests/Set2/P_set2/sinusoidalChirpInput_PControl.csv'
Adaptive_csv = 'ControlComparison/DynamicTests/Set2/Adapt_set2/sinusoidalChirpInput_AdaptiveControl.csv'
MPC_csv = 'ControlComparison/DynamicTests/mpc_traj_10/sinusoidalChirpInput_mpc.csv'

# Data structure: [time (t), pressure reference (pref), pressure measurement (pmes), compressor input (uc), valve input (uv), current measurement (I)]
p_t = []
p_ref = []
p_pmes = []
p_uc = []
p_uv = []
p_I = []
p_f = []  


adapt_t = []
adapt_ref = []
adapt_pmes = []
adapt_uc = []
adapt_uv = []
adapt_I = []
adapt_pm = []
adapt_f = []

mpc_t = []
mpc_ref = []
mpc_pmes = []
mpc_u = []
mpc_I = []
mpc_f = []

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
        p_f.append(float(row[6]))
        
    p_t = np.array(p_t)/1000  # Convert to seconds
    p_ref = np.array(p_ref)
    p_pmes = np.array(p_pmes)
    p_uc = np.array(p_uc)
    p_uv = np.array(p_uv)
    p_I = np.array(p_I)
    p_f = np.array(p_f)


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
        adapt_f.append(float(row[7]))
    adapt_t = np.array(adapt_t)/1000  # Convert to seconds
    adapt_ref = np.array(adapt_ref)
    adapt_pmes = np.array(adapt_pmes)
    adapt_uc = np.array(adapt_uc)
    adapt_uv = np.array(adapt_uv)
    adapt_I = np.array(adapt_I)
    adapt_pm = np.array(adapt_pm)
    adapt_f = np.array(adapt_f)

with open(MPC_csv, 'r') as csvfile:
    reader = csv.reader(csvfile)
    next(reader)  # Skip header
    for row in reader:
        mpc_t.append(float(row[0]))
        mpc_ref.append(float(row[1]))
        mpc_pmes.append(float(row[2]))
        mpc_u.append(float(row[3]))
        mpc_I.append(float(row[4]))
        mpc_f.append(float(row[5]))
    mpc_t = np.array(mpc_t)
    mpc_ref = np.array(mpc_ref)
    mpc_pmes = np.array(mpc_pmes)
    mpc_u = np.array(mpc_u)
    mpc_I = np.array(mpc_I)
    mpc_f = np.array(mpc_f)
    
# Subtracting baseline current
p_I = p_I - np.min(p_I)
adapt_I = adapt_I - np.min(adapt_I)
mpc_I = mpc_I - np.min(mpc_I)

# Split mpc_u : mpc_uc = mpc_u when mpc_u is positive, otherwise mpc_uc = 0
# mpc_uv = mpc_u when mpc_u is negative, otherwise mpc_uv = 0
mpc_uc = np.where(mpc_u > 0, mpc_u, 0)
mpc_uv = np.where(mpc_u < 0, mpc_u, 0)*(-1)  # Make uv positive

fig, axs = plt.subplots(3, 1, figsize=(7, 10), sharex=True)

# --- Helper: time ↔ frequency mapping ---
f0, f1 = p_f[0], p_f[-1]        # start and end frequencies
t0, t1 = p_t[0], p_t[-1]        # start and end times

def time_to_freq(t):
    return f0 + (f1 - f0) * (t - t0) / (t1 - t0)

def freq_to_time(f):
    return t0 + (t1 - t0) * (f - f0) / (f1 - f0)

# --- Subplot 1: P Control ---
axs[0].plot(p_t, p_ref, label='Reference', color='black', linestyle='--')
axs[0].plot(p_t, p_pmes, label='P Control', color='tab:blue')
axs[0].set_title('Chirp Sinusoidal Pressure Tracking with P Control')
axs[0].set_ylabel('Pressure (kPa)')
# axs[0].legend(loc = 'bottom right')
axs[0].grid()

# --- Subplot 2: Adaptive Control ---
axs[1].plot(adapt_t, adapt_ref, label='Reference', color='black', linestyle='--')
axs[1].plot(adapt_t, adapt_pmes, label='ANL Control', color='tab:green')
axs[1].set_title('Chirp Sinusoidal Pressure Tracking with Adaptive Nonlinear Control')
axs[1].set_ylabel('Pressure (kPa)')
# axs[1].legend(loc = 'bottom right')
axs[1].grid()

# --- Subplot 3: MPC ---
axs[2].plot(mpc_t, mpc_ref, label='Reference', color='black', linestyle='--')
axs[2].plot(mpc_t, mpc_pmes, label='Adaptive MPC', color='tab:red')
axs[2].set_title('Chirp Sinusoidal Pressure Tracking with Adaptive MPC')
axs[2].set_ylabel('Pressure (kPa)')
axs[2].set_xlabel('Time (s)')
# axs[2].legend(loc = 'bottom right')
axs[2].grid()

# --- Add frequency axis below time axis ---
ax_freq = axs[2].secondary_xaxis('bottom', functions=(time_to_freq, freq_to_time))
ax_freq.xaxis.set_label_position('bottom')
ax_freq.xaxis.set_ticks_position('bottom')
ax_freq.spines['bottom'].set_position(('outward', 40))  # move it further down
ax_freq.set_xlabel("Frequency (Hz)")

plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/combined_pressure_frequency.png', dpi=300)
plt.show()

# Tracking performance metrics
def tracking_performance(t, ref, meas, transient=5):
    idx = t >= transient
    error = ref[idx] - meas[idx]
    mse = np.mean(error**2)
    rmse = np.sqrt(mse)
    return mse, rmse

# Error against frequency, skipping initial transient (first 5 seconds)
def error_vs_frequency(t, f, ref, meas, transient=5):
    idx = t >= transient
    f = f[idx]
    error = np.abs(ref[idx] - meas[idx])
    return f, error

transient_time = 5  # seconds

f_p, error_p = error_vs_frequency(p_t, p_f, p_ref, p_pmes, transient=transient_time)
f_adapt, error_adapt = error_vs_frequency(adapt_t, adapt_f, adapt_ref, adapt_pmes, transient=transient_time)
f_mpc, error_mpc = error_vs_frequency(mpc_t, mpc_f, mpc_ref, mpc_pmes, transient=transient_time)

fig, axs = plt.subplots(1, 3, figsize=(18, 5), sharey=True)

axs[0].plot(f_p, error_p, color='tab:blue')
axs[0].set_title('P Control Error')
axs[0].set_xlabel('Frequency (Hz)')
axs[0].set_ylabel('Absolute Error (kPa)')
axs[0].grid()

axs[1].plot(f_adapt, error_adapt, color='tab:green')
axs[1].set_title('ANL Control Error')
axs[1].set_xlabel('Frequency (Hz)')
axs[1].grid()

axs[2].plot(f_mpc, error_mpc, color='tab:red')
axs[2].set_title('Adaptive MPC Error')
axs[2].set_xlabel('Frequency (Hz)')
axs[2].grid()

plt.suptitle('Absolute Tracking Error vs Frequency')
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.savefig('ControlComparison/DynamicTests/error_vs_frequency.png', dpi=300)
plt.show()


# Tracking metrics after transient
P_mse, P_rmse = tracking_performance(p_t, p_ref, p_pmes, transient=transient_time)
adapt_mse, adapt_rmse = tracking_performance(adapt_t, adapt_ref, adapt_pmes, transient=transient_time)
mpc_mse, mpc_rmse = tracking_performance(mpc_t, mpc_ref, mpc_pmes, transient=transient_time)

print("Tracking Performance Metrics (after 5s transient):")
print(f"P Control: MSE = {P_mse:.3f} kPa^2, RMSE = {P_rmse:.3f} kPa")
print(f"Adaptive Control: MSE = {adapt_mse:.3f} kPa^2, RMSE = {adapt_rmse:.3f} kPa")
print(f"MPC: MSE = {mpc_mse:.3f} kPa^2, RMSE = {mpc_rmse:.3f} kPa")



# Plot the moving average of error for better visualization
def moving_average_time(t, data, window_time=1.0):
    """
    Compute time-based moving average.
    
    Parameters:
        t : np.ndarray
            Time array (monotonic, same length as data).
        data : np.ndarray
            Data array to smooth.
        window_time : float
            Window size in seconds.
    Returns:
        t_ma : np.ndarray
            Time points aligned with the averaged data.
        ma : np.ndarray
            Moving average values.
    """
    ma = []
    t_ma = []
    start_idx = 0
    for i in range(len(t)):
        # Slide start index until window fits in [t[i] - window_time, t[i]]
        while t[i] - t[start_idx] > window_time:
            start_idx += 1
        ma.append(np.mean(data[start_idx:i+1]))
        t_ma.append(t[i])
    return np.array(t_ma), np.array(ma)


# Example usage for each controller
averaging_time = 6.0 # seconds

t_p_ma, err_p_ma = moving_average_time(p_t, np.abs(error_p), window_time=averaging_time)
t_adapt_ma, err_adapt_ma = moving_average_time(adapt_t, np.abs(error_adapt), window_time=averaging_time)
t_mpc_ma, err_mpc_ma = moving_average_time(mpc_t, np.abs(error_mpc), window_time=averaging_time)

f_p_ma = time_to_freq(t_p_ma)
f_adapt_ma = time_to_freq(t_adapt_ma)
f_mpc_ma = time_to_freq(t_mpc_ma)

fig, ax = plt.subplots(figsize=(10, 5))

# --- Helper: linear time → frequency mapping ---
t0, t1 = t_p_ma[0], t_p_ma[-1]       # start and end time (from P control)
f0, f1 = f_p_ma[0], f_p_ma[-1]       # start and end frequency (from P control)

# --- Plot moving average vs time ---
ax.plot(t_p_ma, err_p_ma, label='P Control Error', color='tab:blue')
ax.plot(t_adapt_ma, err_adapt_ma, label='ANL Control Error', color='tab:green')
ax.plot(t_mpc_ma, err_mpc_ma, label='Adaptive MPC Error', color='tab:red')

ax.set_title('Moving Average of Absolute Tracking Error (6s window)')
ax.set_xlabel('Time (s)')
ax.set_ylabel('Absolute Error (kPa)')
ax.grid()
ax.legend()

# --- Secondary x-axis for frequency (below time axis) ---
ax_freq = ax.secondary_xaxis('bottom', functions=(time_to_freq, freq_to_time))
ax_freq.xaxis.set_label_position('bottom')
ax_freq.xaxis.set_ticks_position('bottom')
ax_freq.spines['bottom'].set_position(('outward', 40))  # move it further down
ax_freq.set_xlabel('Frequency (Hz)')

plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/moving_average_error.png', dpi=300)
plt.show()

# The time-point whent the moving average error exceeds a threshold (e.g., 4 kPa), and the corresponding frequency at that time
error_threshold = 4.0  # kPa
def time_exceeding_threshold(t_ma, err_ma, threshold):
    for i in range(len(err_ma)):
        if err_ma[i] > threshold:
            return t_ma[i], i
    return None, None

t_p_exceed, idx_p = time_exceeding_threshold(t_p_ma, err_p_ma, error_threshold)
t_adapt_exceed, idx_adapt = time_exceeding_threshold(t_adapt_ma, err_adapt_ma, error_threshold)
t_mpc_exceed, idx_mpc = time_exceeding_threshold(t_mpc_ma, err_mpc_ma, error_threshold)

f_p_exceed = p_f[np.searchsorted(p_t, t_p_exceed)] if t_p_exceed else None
f_adapt_exceed = adapt_f[np.searchsorted(adapt_t, t_adapt_exceed)] if t_adapt_exceed else None
f_mpc_exceed = mpc_f[np.searchsorted(mpc_t, t_mpc_exceed)] if t_mpc_exceed else None

print("\nTime when moving average error exceeds threshold of 4 kPa:")
if t_p_exceed:
    print(f"P Control: Time = {t_p_exceed:.2f} s, Frequency = {f_p_exceed:.2f} Hz")
else:
    print("P Control: Error never exceeds threshold.")
if t_adapt_exceed:
    print(f"Adaptive Control: Time = {t_adapt_exceed:.2f} s, Frequency = {f_adapt_exceed:.2f} Hz")
else:
    print("Adaptive Control: Error never exceeds threshold.")
if t_mpc_exceed:
    print(f"MPC: Time = {t_mpc_exceed:.2f} s, Frequency = {f_mpc_exceed:.2f} Hz")
else:
    print("MPC: Error never exceeds threshold.")    


