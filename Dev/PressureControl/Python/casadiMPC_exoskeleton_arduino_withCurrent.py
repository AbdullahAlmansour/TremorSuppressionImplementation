############################################################
# CasADi MPC Example # Date: 19/07/2025
# This script implements Model Predictive Controller for
# trajectory tracking using CasADi.
# In this example, a controller is implemented in simulation
# on a nonlinear system to track a sinusoidal reference.
# Modifications may include difference sinusoidal references,
# and modified system dynamics.
##############################################################

## Importing libraries
import casadi as ca
import numpy as np
import matplotlib.pyplot as plt
import serial
import time
import csv


Test_Number = 2  # Change this number to select different test cases

if Test_Number == 1:
    CSV_FILENAME = 'stepInput_mpc.csv'
elif Test_Number == 2:
    CSV_FILENAME = 'sinusoidalInput_mpc3ms.csv'
elif Test_Number == 3:
    CSV_FILENAME = 'triangularInput_mpc.csv'
elif Test_Number == 4:
    CSV_FILENAME = 'sinusoidalChirpInput_mpc.csv'
else:
    CSV_FILENAME = 'disturbed08_sinusoidalInput_mpc.csv'

## Simulation parameters
sim_time = 60  # Total simulation time (seconds)
dt = 0.003  # time step (seconds)
steps = int(sim_time / dt) # Total number of steps in simulation


# Sinusoidal Reference: 40 kPa with frequency f (Hz)
def sinusoidal_ref(f, t_grid):
    pref = 40.0 + 20.0 * np.sin(2 * np.pi * f * t_grid)
    pref_dot = 20.0 * 2 * np.pi * f * np.cos(2 * np.pi * f * t_grid)
    return pref, pref_dot

# Step Reference: changes in pressure at defined times
def step_ref(t_grid):
    pref = np.zeros_like(t_grid, dtype=float)
    pref[(t_grid >= 10) & (t_grid < 20)] = 40.0
    pref[(t_grid >= 20) & (t_grid < 30)] = 20.0
    pref[(t_grid >= 30) & (t_grid < 40)] = 40.0
    # pref is 0 elsewhere
    pref_dot = np.zeros_like(t_grid, dtype=float)
    return pref, pref_dot

# Triangular Reference: 20 kPa to 60 kPa in half period
def triangular_ref(f, t_grid):
    period = 1.0 / f  
    t_mod = np.fmod(t_grid, period) # Modulo operation to repeat every period
    half_period = period / 2.0

    pref = np.where(
        t_mod < half_period,
        20.0 + 40.0 * (t_mod / half_period),                   # Ascending
        60.0 - 40.0 * ((t_mod - half_period) / half_period)    # Descending
    )
    pref_dot = np.where(
        t_mod < half_period,
        40.0 / half_period,
        -40.0 / half_period
    )
    return pref, pref_dot

# Sinusoidal Chirp Reference: frequency increases linearly over 60 s
def sinusoidal_chirp_ref(t_grid):
    # Frequency sweep: 0.05 Hz -> 1 Hz 
    f_min = 0.05
    f_max = 1.0
    T = 60.0
    f = f_min + (f_max - f_min) * (t_grid / T)
    pref = 30.0 + 10.0 * np.sin(2 * np.pi * f * t_grid)
    pref_dot = 10.0 * 2 * np.pi * f * np.cos(2 * np.pi * f * t_grid)
    return pref, pref_dot, f



### System Dynamics and MPC Setup
# Symbolic variables
p = ca.MX.sym('p')   # System State (pressure)
u = ca.MX.sym('u')   # System Control Input (Compressor input (+) and Valve input (-))
# theta = ca.MX.sym('theta')  # Adaptive parameter


## MPC optimization variables
N = 10  # Prediction horizon
Q = 10.0   # weight on tracking error
R = 1.0  # weight on control effort
D = 1000.0 # weight on control rate change
U_opt = ca.MX.sym('U', N)  # Control inputs over horizon (optimization variables)
U_prev = ca.MX.sym('U_prev')  # Previous control input (for rate change penalty)
p0 = ca.MX.sym('p0')          # Initial state at time k=0
pref = ca.MX.sym('pref', N)   # Reference trajectory over horizon

## System dynamics
# Parameters

K_c = 69.1
tauMin_c = 1.3538
alpha_c = 4.133
rho_c = 0.125
inv_rho_c = 8.0


tauMin_v = 1.26397
alpha_v = 10.9277
rho_v = 1.0
inv_rho_v = 1.0


# Dynamic equation
def smooth_pos(u, eps=1e-3): # A relu-like function
    return 0.5 * (u + ca.sqrt(u**2 + eps))
uc = smooth_pos(u)
uv = smooth_pos(-u)

tau_c = alpha_c * ((1/(uc**rho_c)) - 1) + tauMin_c
tau_v = alpha_v * ((1/uv) - 1) + tauMin_v

p_next = p + dt*(K_c - p)/tau_c  - dt*p/tau_v
Pdyn = ca.Function('f', [p, u], [p_next])

## Cost function initiliasation and Non-Linear Programming (NLP) setup
# Initial cost function
cost = 0 # Initialize cost function
p_k = p0 # set to initial state
theta_hat = 0.0 # Adaptive parameter initialization

for k in range(N): # Initial cost calculation
    u_k = U_opt[k]
    u_k_prev = U_prev if k == 0 else U_opt[k-1]
    p_k = Pdyn(p_k, u_k)
    cost += Q * (p_k - pref[k])**2 + R * u_k**2 + D * (u_k - u_k_prev)**2

# NLP setup
params = ca.vertcat(p0, pref, U_prev)  # Parameters vector
nlp = {'x': U_opt, 'f': cost, 'p': params}
opts = {'ipopt.print_level': 0, 'print_time': 0}
solver = ca.nlpsol('solver', 'ipopt', nlp, opts)

################## Implementation ##################
# Communication with Arduino
port = '/dev/tty.usbmodem1101'  # Adjust this to your Arduino port
baud = 115200
timeout = 0.020  # Timeout for serial read
ser = serial.Serial(port, baudrate=baud, timeout=timeout)
time.sleep(2)  # Wait for Arduino to reset


## MPC Setup
# Adaptive parameter initialization
alpha = 0.0
theta_hat = 0.0

# Time axis for plotting
T = 10.0
f = 1.0 / T
time_axis = np.arange(steps + 1) * dt

p_init = 0.0  # Initial pressure
# Wait for arduino to send initial pressure
while True:
    # Read 3 bytes: 1 byte pressure + 2 bytes current
    response = ser.read(3)
    if len(response) == 3:
        # Pressure
        pressure_byte = response[0]
        p_current = 0
        p_init = (pressure_byte / 255.0) * 115.0  # Scale to 0–115 kPa

        # Current
        I_low = response[1]
        I_high = response[2]
        I_int = (I_high << 8) | I_low
        I_current = I_int / 10.0  # Convert back from deci-mA to mA

        # Initialize trajectory and prediction
        p_predicted = 0  # Initial prediction
        time_samples = []
        ref_traj = []  # Reference trajectory
        p_traj = [0]     # Pressure trajectory
        pred_traj = [p_predicted] # Predicted trajectory
        I_traj = [I_current]     # Current trajectory
        uc_traj = []           # Control trajectory
        uv_traj = []           # Control trajectory
        u_traj = []              # Control trajectory
        if Test_Number == 4:
            f_traj = []
        pred_error = 0.0

        
        print(f"Initial Pressure: {p_init:.2f} kPa, Current: {I_current:.2f} mA")
        break
    else:
        print("Waiting for initial pressure and current from Arduino...")
        time.sleep(0.1)


# Main MPC loop
print("Starting MPC loop...")
# timer
tcurrent = time.time()
tprev = tcurrent
for t in range(steps):

    pred_error = p_predicted - p_current
    theta_hat -= alpha * pred_error

    # Sinusoidal reference
    t_grid = np.array([t + k for k in range(N)]) * dt
    if Test_Number == 1:
        ref, _ = step_ref(t_grid)
    elif Test_Number == 2:
        ref, _ = sinusoidal_ref(f, t_grid)
    elif Test_Number == 3:
        ref, _ = triangular_ref(f, t_grid)
    elif Test_Number == 4:
        ref, _, f_inst = sinusoidal_chirp_ref(t_grid)
        f_traj.append(f_inst[0])
    else:
        ref, _ = sinusoidal_ref(f, t_grid)


    u_prev_val = u_traj[-1] if u_traj else 0.0
    # Solve MPC
    sol = solver(x0=np.zeros(N),
                 p=np.concatenate(([p_current], ref, [u_prev_val])),
                 lbx=-1.0, ubx=1.0)
    
    u_opt = sol['x'].full().flatten()
    u_applied = float(np.clip(u_opt[0], -1.0, 1.0))  # Clamp for safety
    u_traj.append(u_applied)

    # Encode u ∈ [-1.0, 1.0] as byte (0–255)
    # u_applied + 1.0 --> (0 to 2) times 127.5 --> (0 to 255) == byte
    u_byte = int((u_applied + 1.0) * 127.5)
    ser.write(bytes([u_byte]))

    tcurrent = time.time()
    tdiff = tcurrent - tprev
    tprev = tcurrent

    # Wait for the next time step if necessary
    if tdiff < dt:
        time.sleep(dt - tdiff)  
    

    # Read 3 bytes: pressure + 2-byte current
    response = ser.read(3)
    if len(response) == 3:
        # Pressure
        pressure_byte = response[0]
        # filt_alpha = 0.9
        # Low-pass filter for pressure reading
        # p_current = (pressure_byte / 255.0) * 115.0  - p_init  # Scale to 0–115 kPa and offset by initial pressure
        p_current_raw = (pressure_byte / 255.0) * 115.0  - p_init
        # p_current = filt_alpha * p_current_raw + (1 - filt_alpha) * p_current
        p_current = p_current_raw  # No filtering for now

        # Current
        I_low = response[1]
        I_high = response[2]
        I_mA = (I_low + (I_high << 8)) / 10.0  # Convert back from deci-mA
        # print(f"[Step {t}] Pressure: {p_current:.2f} kPa, Current: {I_mA:.2f} mA, Control: {u_applied:.2f}")

    else:
        # If no response, use the last known pressure
        print(f"[Warning] No response at step {t}, using previous pressure")
        p_current = p_traj[-1]
        I_mA = I_traj[-1]  # Keep track of last current too, if needed

    # Predict next state
    p_predicted = Pdyn(p_current, u_applied).full().flatten()[0]
    time_samples.append(t * dt)
    p_traj.append(p_current)
    ref_traj.append(ref[0])
    I_traj.append(I_mA)  # Save current trajectory if desired
    u_traj.append(u_applied)  # Save control input trajectory
    pred_traj.append(p_predicted)

# Send final value of 0 to stop the compressor
ser.write(bytes([0]))
# Close the serial connection
ser.close()


# Plotting Tracking Results and Current
plt.figure(figsize=(12, 8))
plt.subplot(2, 1, 1)
plt.plot(time_samples, ref_traj, 'r--', label='Reference Pressure (kPa)', linewidth=2)
plt.plot(time_samples, p_traj[:-1], 'b-', label='Measured Pressure (kPa)', linewidth=2)
plt.xlabel('Time (s)')
plt.ylabel('Pressure (kPa)')
plt.title('MPC Pressure Tracking')
plt.ylim(0, 120)
plt.legend()
plt.grid(True)
plt.subplot(2, 1, 2)
plt.plot(time_samples, I_traj[:-1], 'g-', label='Measured Current (mA)', linewidth=2)
plt.xlabel('Time (s)')
plt.ylabel('Current (mA)')
plt.title('Measured Current from Compressor')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


# Save results in a CSV file: t, refm pmes, uc, uv, I

# Save trajectories: time, reference, pressure, control_compressor, control_valve, current
with open(CSV_FILENAME, mode='w', newline='') as file:
    writer = csv.writer(file)
    # Write header
    if Test_Number == 4:
        writer.writerow(['Time (s)', 'Reference Pressure (kPa)', 'Measured Pressure (kPa)', 'Control Input', 'Measured Current (mA)', 'Inst Frequency (Hz)', 'Predicted Pressure (kPa)'])
    else:
        writer.writerow(['Time (s)', 'Reference Pressure (kPa)', 'Measured Pressure (kPa)', 'Control Input', 'Measured Current (mA)', 'Predicted Pressure (kPa)'])
    # Write data rows
    for i in range(len(time_samples)):
        if Test_Number == 4:
            writer.writerow([time_samples[i], ref_traj[i], p_traj[i], u_traj[i], I_traj[i], f_traj[i]])
        else:
            writer.writerow([time_samples[i], ref_traj[i], p_traj[i], u_traj[i], I_traj[i], pred_traj[i]])
