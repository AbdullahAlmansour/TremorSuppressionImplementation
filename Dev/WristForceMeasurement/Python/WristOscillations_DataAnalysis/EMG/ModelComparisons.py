# Comparison between MLP, SVR and Linear Regression models for EMG-based wrist angle prediction
import os
import glob
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from scipy.signal import butter, lfilter
import matplotlib.pyplot as plt
import joblib
import pandas as pd

from WristOscillationsData import WristOscillationsData
from WristOscillations_MLP import MLPModel
from WristOscillations_Linear import LinearModel
from WristOscillations_SVR import SVRModel

# Dataset Directory
dataset_name = "EMG_Dataset3"
project_root = Path(__file__).resolve().parents[3]
csv_directory = str(project_root / "Data" / "WristOscillations_EMG" / dataset_name)


# Load the test dataset
def objects_list(directory, output_type):
    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    objects = [] 
    
    for file in csv_files:
        obj = WristOscillationsData(
            file,
            output_type=output_type,
            rolling_window=0.2
        )
        objects.append(obj)

    return objects

def concatenate_objects(objects):
    if not objects:
        return None, None, None

    X, y, t = [], [], []
    offset = 0

    for obj in objects:
        X.append(obj.X)
        y.append(obj.y.reshape(-1, 1))
        t.append((obj.time + offset).reshape(-1, 1))
        offset += obj.time[-1] - obj.time[0]

    X_all = np.vstack(X)
    y_all = np.vstack(y).reshape(-1) 
    t_all = np.vstack(t).reshape(-1) 

    return X_all, y_all, t_all

def butter_lowpass(cutoff, fs, order=1):
    nyquist = 0.5 * fs
    normal_cutoff = cutoff / nyquist
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return b, a

# Evaluate the models
def RMSE(x, y):
    return np.sqrt(np.mean((y - x)**2))

def r2_adj(y_true, y_pred, n_features):
    """Calculate the adjusted R² score."""
    n_samples = len(y_true)
    r2 = r2_score(y_true, y_pred)
    return 1 - (1 - r2) * (n_samples - 1) / (n_samples - n_features - 1)


test_directory = str(Path(csv_directory) / "Test")
test_obj_list = objects_list(test_directory, output_type="angle")
X_test, y_test, t_test = concatenate_objects(test_obj_list)


# Model Directory
model_directory = project_root / "Models" 

SVR_model = model_directory / "SVR_EMG_angle.joblib"
MLP_model = model_directory / "MLP_EMG_angle.joblib"
Lin_model = model_directory / "Linear_EMG_angle.joblib"

# Load the pre-trained models
MLP = joblib.load(MLP_model)
Lin = joblib.load(Lin_model)
SVR = joblib.load(SVR_model)


# y_pred_MLP = MLP.predict(X_test)
# y_pred_Lin = Lin.predict(X_test)
# y_pred_SVR = SVR.predict(X_test)

y_pred_MLP = MLP.predict(X_test, LPF=True, fs=500.0, fc=10.0, order=1)
y_pred_Lin = Lin.predict(X_test, LPF=True, fs=500.0, fc=10.0, order=1)
y_pred_SVR = SVR.predict(X_test, LPF=True, fs=500.0, fc=10.0, order=1)

# First Order Butterworth Low-Pass Filter (Causal)
fc = 10.0  # Cutoff frequency in Hz
order = 1  # Filter order
fs = 500  # Sampling frequency in Hz

mlp_r2 = r2_adj(y_test, y_pred_MLP, X_test.shape[1])
lin_r2 = r2_adj(y_test, y_pred_Lin, X_test.shape[1])
svr_r2 = r2_adj(y_test, y_pred_SVR, X_test.shape[1])

mlp_rmse = RMSE(y_pred_MLP, y_test)
lin_rmse = RMSE(y_pred_Lin, y_test)
svr_rmse = RMSE(y_pred_SVR, y_test)


# --- SAVE PREDICTIONS TO CSV ---
# Flatten the arrays to ensure they are 1D for the DataFrame
results_df = pd.DataFrame({
    'Time_s': t_test.flatten(),
    'True_Angle': y_test.flatten(),
    'MLP_Prediction': y_pred_MLP.flatten(),
    'Linear_Prediction': y_pred_Lin.flatten(),
    'SVR_Prediction': y_pred_SVR.flatten()
})

# Save to the project root directory alongside your figures
csv_output_path = project_root / "Model_Predictions_EMG.csv"
results_df.to_csv(csv_output_path, index=False)
print(f"Predictions successfully saved to: {csv_output_path}")
# -------------------------------



# Printing Training and Testing Metrics
print("Model Performance Metrics:")
print(f"MLP: R²_adj = {mlp_r2:.4f}, RMSE = {RMSE(y_pred_MLP, y_test):.4f}")
print(f"Linear Regression: R²_adj = {lin_r2:.4f}, RMSE = {RMSE(y_pred_Lin, y_test):.4f}")
print(f"SVR: R²_adj = {svr_r2:.4f}, RMSE = {RMSE(y_pred_SVR, y_test):.4f}") 

# 

# --- Plotting ---

# 1. Main Figure: Full Timeline
fig1, ax1 = plt.subplots(figsize=(12, 6))

ax1.plot(t_test, y_test, label='True Force', color='black', linewidth=2)
ax1.plot(t_test, y_pred_MLP, label=f'MLP Prediction (R²_adj={mlp_r2:.4f}, RMSE={RMSE(y_pred_MLP, y_test):.4f})', linestyle='--')
ax1.plot(t_test, y_pred_Lin, label=f'Linear Regression Prediction (R²_adj={lin_r2:.4f}, RMSE={RMSE(y_pred_Lin, y_test):.4f})', linestyle=':')
ax1.plot(t_test, y_pred_SVR, label=f'SVR Prediction (R²_adj={svr_r2:.4f}, RMSE={RMSE(y_pred_SVR, y_test):.4f})', linestyle='-.')



ax1.set_title('Model Comparison for EMG-based Force Prediction')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Normalised Force')
ax1.legend(loc='upper right')
ax1.grid(True)

plt.tight_layout()
plt.savefig(str(project_root / "Model_Comparison_EMG_Full.png"))


# 2. Zoomed Figure: 35s to 40s
# Using a slightly smaller figure size, which often works well for inset components
fig2, ax2 = plt.subplots(figsize=(8, 4)) 

ax2.plot(t_test, y_test, color='black', linewidth=2)
ax2.plot(t_test, y_pred_MLP, linestyle='--')
ax2.plot(t_test, y_pred_Lin, linestyle=':')
ax2.plot(t_test, y_pred_SVR, linestyle='-.')

ax2.set_xlim(35, 40)
ax2.set_title('Zoomed View (35s - 40s)')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('Normalised Force')
ax2.grid(True)

plt.tight_layout()
plt.savefig(str(project_root / "Model_Comparison_EMG_Zoom.png"))

# Show both plots
plt.show()


