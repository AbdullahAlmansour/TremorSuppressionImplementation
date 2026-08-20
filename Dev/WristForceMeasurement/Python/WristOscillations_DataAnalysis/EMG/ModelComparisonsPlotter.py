import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.metrics import r2_score

# --- Setup & Data Loading ---
project_root = Path(__file__).resolve().parents[3]
csv_path = project_root / "Model_Predictions_EMG.csv"

# Load the saved data
df = pd.read_csv(csv_path)

t_test = df['Time_s'].values
y_test = df['True_Angle'].values
y_pred_MLP = df['MLP_Prediction'].values
y_pred_Lin = df['Linear_Prediction'].values
y_pred_SVR = df['SVR_Prediction'].values

# Number of features used in the original model (required for R^2_adj)
n_features = 4 # Update this integer to match your actual X_test.shape[1]

# --- Metric Functions ---
def RMSE(x, y):
    return np.sqrt(np.mean((y - x)**2))

def r2_adj(y_true, y_pred, n_features):
    n_samples = len(y_true)
    r2 = r2_score(y_true, y_pred)
    return 1 - (1 - r2) * (n_samples - 1) / (n_samples - n_features - 1)

# --- Calculate Metrics ---
mlp_r2 = r2_adj(y_test, y_pred_MLP, n_features)
lin_r2 = r2_adj(y_test, y_pred_Lin, n_features)
svr_r2 = r2_adj(y_test, y_pred_SVR, n_features)


# --- Plotting (Separated Full and Zoomed Views) ---

# 1. Main Figure: Full Timeline
fig1, ax1 = plt.subplots(figsize=(12, 6))
ax1.plot(t_test, y_test, label='Ground Truth', color='black', linewidth=2)
ax1.plot(t_test, y_pred_MLP, label=f'MLP', linestyle='-', color='blue')
ax1.plot(t_test, y_pred_Lin, label=f'Linear', linestyle='-', color='green')
ax1.plot(t_test, y_pred_SVR, label=f'SVR', linestyle='-', color='red')

# MLP (R²_adj={mlp_r2:.4f}, RMSE={RMSE(y_pred_MLP, y_test):.4f})
# Linear (R²_adj={lin_r2:.4f}, RMSE={RMSE(y_pred_Lin, y_test):.4f})
# SVR (R²_adj={svr_r2:.4f}, RMSE={RMSE(y_pred_SVR, y_test):.4f})

ax1.set_title('Model Comparison for EMG-based Wrist Force Prediction')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Normalised Force')
ax1.legend(loc='upper right')
ax1.grid(True)

plt.tight_layout()
plt.savefig(str(project_root / "Model_Comparison_EMG_Full.png"))

# 2. Zoomed Figure: 35s to 40s
fig2, ax2 = plt.subplots(figsize=(8, 4)) 
ax2.plot(t_test, y_test, color='black', linewidth=2)
ax2.plot(t_test, y_pred_MLP, linestyle='-', color='blue')
ax2.plot(t_test, y_pred_Lin, linestyle='-', color='green')
ax2.plot(t_test, y_pred_SVR, linestyle='-', color='red')

ax2.set_xlim(35, 40)
ax2.set_title('Zoomed View (35s - 40s)')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('Normalised Force')
ax2.grid(True)

plt.tight_layout()
plt.savefig(str(project_root / "Model_Comparison_EMG_Zoom.png"))

plt.show()

# Print a summary of the metrics for each model
print(f"MLP Model: Adjusted R² = {mlp_r2:.4f}, RMSE = {RMSE(y_pred_MLP, y_test):.4f}")
print(f"Linear Model: Adjusted R² = {lin_r2:.4f}, RMSE = {RMSE(y_pred_Lin, y_test):.4f}")
print(f"SVR Model: Adjusted R² = {svr_r2:.4f}, RMSE = {RMSE(y_pred_SVR, y_test):.4f}")


