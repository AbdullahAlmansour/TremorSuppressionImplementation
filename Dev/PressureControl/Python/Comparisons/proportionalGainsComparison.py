import csv
import matplotlib.pyplot as plt
import numpy as np
import os

# Get csv file names in the directory Data/SinusoidalTrajectoryTracking_ProportionalTuning/

directory = "Data/SinusoidalTrajectoryTracking_ProportionalTuning/"
csv_files = [f for f in os.listdir(directory) if f.endswith('.csv')]
t = [[] for _ in csv_files]
prefs = [[] for _ in csv_files]
pmes = [[] for _ in csv_files]
uc = [[] for _ in csv_files]
uv = [[] for _ in csv_files]

i = 0
for csv_file in csv_files:
    file_path = os.path.join(directory, csv_file)
    data = csv.DictReader(open(file_path))
    for row in data:
        t[i].append(float(row['t'])/1000.0)  # Convert ms to seconds
        prefs[i].append(float(row['pref']))
        pmes[i].append(float(row['pmes']))
        uc[i].append(float(row['uc']))
        uv[i].append(float(row['uv']))
        
    i += 1

# Mask data with t>10s
RMSE = []

import re
def extract_values(filename):
    match = re.search(r"kpc([\d_]+)_kpv([\d_]+)", filename)
    if match:
        return tuple(float(x.replace("_", ".")) for x in match.groups())
    return None  # in case format doesn't match

# Print RMSE table header
# print(f"Kpc\tKpv\tRMSE (kPa)")

for i in range(len(csv_files)):
    file = csv_files[i]
    [kpc, kpv] = extract_values(file)

    t[i] = np.array(t[i])
    prefs[i] = np.array(prefs[i])
    pmes[i] = np.array(pmes[i])
    uc[i] = np.array(uc[i])
    uv[i] = np.array(uv[i])
    
    mask = t[i] >= 10
    t[i] = t[i][mask]
    prefs[i] = prefs[i][mask]
    pmes[i] = pmes[i][mask]
    uc[i] = uc[i][mask]
    uv[i] = uv[i][mask]

    rmse = ((pmes[i] - prefs[i]) ** 2).mean() ** 0.5
    RMSE.append(rmse)

    # # Plot 
    # plt.subplot(2, 1, 1)
    # plt.plot(t[i], prefs[i], label='Reference Pressure (pref)', linestyle='--')
    # plt.plot(t[i], pmes[i], label='Measured Pressure (pmes)')
    # plt.xlabel('Time (s)')
    # plt.ylabel('Pressure (kPa)')
    # plt.title(f'Pressure Tracking (kpc={kpc}, kpv={kpv}) with RMSE={rmse:.3f} kPa')
    # # plt.legend()
    # plt.grid()
    # plt.subplot(2, 1, 2)
    # plt.plot(t[i], uc[i], label='Control Signal (uc)')
    # plt.plot(t[i], uv[i], label='Velocity Control Signal (uv)')
    # plt.xlabel('Time (s)')
    # plt.ylabel('Control Signal')
    # plt.title(f'Control Signals (kpc={kpc}, kpv={kpv})')
    # # plt.legend()
    # plt.grid()
    # plt.tight_layout()
    # plt.show()
    # print(f"{kpc}\t{kpv}\t{RMSE[-1]:.3f}")



# print(f"The lowest RMSE is {min(RMSE):.3f} kPa, achieved by file {RMSE.index(min(RMSE))+1}: {csv_files[RMSE.index(min(RMSE))]}")


# Print all RMSE values when kpv=1.1 then all RMSE values when kpc=50, avoid repeatition of kpc=50 and kpv=1.1

print("kpc\tkpv\tRMSE (kPa)")
for i in range(len(csv_files)):
    file = csv_files[i]
    [kpc, kpv] = extract_values(file)
    if kpc == 50:
        print(f"{kpc}\t{kpv}\t{RMSE[i]:.3f}")
for i in range(len(csv_files)):
    file = csv_files[i]
    [kpc, kpv] = extract_values(file)
    if kpv == 1.1:
        print(f"{kpc}\t{kpv}\t{RMSE[i]:.3f}")



