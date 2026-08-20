import numpy as np
import matplotlib.pyplot as plt
import csv

# Read Proportional Control Data
Pstep_csv = 'ControlComparison/DynamicTests/Set2/P_set2/disturbed08_sinusoidalInput_PControl.csv'
Adaptive_csv = 'ControlComparison/DynamicTests/Set2/Adapt_set2/disturbed08_sinusoidalInput_AdaptiveControl.csv'
MPC_csv = 'ControlComparison/DynamicTests/mpc_traj_10/disturbed08_sinusoidalInput_mpc.csv'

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
mpc_pm = []

with open(Pstep_csv, 'r') as csvfile:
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
        mpc_pm.append(float(row[5]))
    mpc_t = np.array(mpc_t)
    mpc_ref = np.array(mpc_ref)
    mpc_pmes = np.array(mpc_pmes)
    mpc_u = np.array(mpc_u)
    mpc_I = np.array(mpc_I)
    mpc_pm = np.array(mpc_pm)
    

# Split mpc_u : mpc_uc = mpc_u when mpc_u is positive, otherwise mpc_uc = 0
# mpc_uv = mpc_u when mpc_u is negative, otherwise mpc_uv = 0
mpc_uc = np.where(mpc_u > 0, mpc_u, 0)
mpc_uv = np.where(mpc_u < 0, mpc_u, 0)*(-1)

# Plot pref and pmes for all control methods in subplots
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(p_t, p_ref, label='Reference', color='black', linestyle='--', zorder=10)
ax.plot(p_t, p_pmes, label='P Control', color='blue')
ax.plot(adapt_t, adapt_pmes, label='NL Control', color='green')
ax.plot(mpc_t, mpc_pmes, label='MPC', color='red')

ax.set_title("Sinusoidal Pressure Tracking with 10% Deterioration (α = 0.9)")
ax.set_xlabel("Time [s]")
ax.set_ylabel("Pressure [kPa]")
ax.legend(loc = 'lower right')
ax.grid()
plt.tight_layout()
plt.savefig("ControlComparison/DynamicTests/disturbed08_comparison.png", dpi=300)
plt.show()


# Plot pm against time
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(adapt_t, adapt_ref, label='Reference', color='black', linestyle='--')
ax.plot(adapt_t, adapt_pmes, label='Measured Pressure',  color='blue', linestyle='--')
ax.plot(adapt_t, adapt_pm, label='NL Predicted Pressure', color='red')
ax.set_title('Adaptive Model Prediction and Measured Pressure with NL Control and 10% Deterioration (α = 0.9)')
ax.set_xlabel('Time (s)')
ax.set_ylabel('Pressure (kPa) / Pressure Derivative (kPa/s)')
ax.legend(loc = 'lower right')
ax.grid()
plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/disturbed08_adaptive_pm.png', dpi=300)
plt.show()


# Plot pm of mpc against time
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(mpc_t, mpc_ref, label='Reference', color='black', linestyle='--')
ax.plot(mpc_t, mpc_pmes, label='Measured Pressure', color='blue', linestyle='--')
ax.plot(mpc_t, mpc_pm, label='MPC Predicted Pressure', color='red')
ax.set_title('MPC Model Prediction and Measured Pressure with MPC and 10% Deterioration (α = 0.9)')
ax.set_xlabel('Time (s)')
ax.set_ylabel('Pressure (kPa)')
ax.legend(loc = 'lower right')
ax.grid()
plt.tight_layout()
plt.savefig('ControlComparison/DynamicTests/disturbed08_mpc_pm.png', dpi=300)
plt.show()



## Tracking performance metrics
from sklearn.metrics import mean_squared_error, mean_absolute_error

def calculate_ame_rmse(t, ref, meas):
    ame = np.mean(np.abs(ref - meas))
    rmse = np.sqrt(np.mean((ref - meas)**2))
    return ame, rmse

p_ame, p_rmse = calculate_ame_rmse(p_t, p_ref, p_pmes)
adapt_ame, adapt_rmse = calculate_ame_rmse(adapt_t, adapt_ref, adapt_pmes)
mpc_ame, mpc_rmse = calculate_ame_rmse(mpc_t, mpc_ref, mpc_pmes)

print(f"P Control: AME = {p_ame:.2f} kPa, RMSE = {p_rmse:.2f} kPa")
print(f"NL Control: AME = {adapt_ame:.2f} kPa, RMSE = {adapt_rmse:.2f} kPa")
print(f"MPC: AME = {mpc_ame:.2f} kPa, RMSE = {mpc_rmse:.2f} kPa")