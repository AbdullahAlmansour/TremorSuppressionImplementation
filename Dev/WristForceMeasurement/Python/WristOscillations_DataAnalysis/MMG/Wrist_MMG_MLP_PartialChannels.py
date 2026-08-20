import os
import glob
import numpy as np
from pathlib import Path
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
from scipy.signal import butter, lfilter

from WristOscillationsDataMMG import WristOscillationsDataMMG


class MLPModel:
    def __init__(self, hidden_layer_sizes=(10, 10), activation='relu', solver='adam', max_iter=10000, alpha=1e-3):
        self.model = MLPRegressor(hidden_layer_sizes=hidden_layer_sizes, activation=activation, 
                                  solver=solver, max_iter=max_iter, alpha=alpha, random_state=42)

    def fit(self, X, y):
        self.model.fit(X, y)

    def predict(self, X, LPF=False, fs=1000.0, fc=2.0, order=1):
        y_pred = self.model.predict(X)
        if LPF:
            nyquist = 0.5 * fs
            b, a = butter(order, fc / nyquist, btype='low')
            y_pred = lfilter(b, a, y_pred)
        return y_pred
    
    def evaluate_R2adj(self, X, y, y_pred):
        r2 = r2_score(y, y_pred)
        n, p = len(y), X.shape[1]
        return 1 - (1 - r2) * (n - 1) / (n - p - 1)


def get_data(directory, output_type):
    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    objects = [WristOscillationsDataMMG(f, output_type=output_type, rolling_window=0.1, normalise=True) for f in csv_files]
    X_all = np.vstack([obj.X for obj in objects])
    y_all = np.vstack([obj.y.reshape(-1, 1) for obj in objects]).ravel()
    return X_all, y_all


def calculate_rmse(y_true, y_pred):
    return np.sqrt(np.mean((y_true - y_pred) ** 2))

def run_iterative_elimination(X_train, X_test, y_train, y_test):
    remaining_sensors = list(range(16)) 
    global_indices = list(range(16, 22)) 
    
    # Pack your exact Adam sweep settings into a configuration dictionary
    adam_config = {
        "hidden_layer_sizes": (4,4,4),
        "activation": 'relu',
        "solver": 'adam',
        "max_iter": 10000,
        "alpha": 1e-3
    }
    
    # 1. Baseline with all 16 sensors + 6 global features using matching arguments
    model = MLPModel(**adam_config)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test, LPF=False)
    
    baseline_r2 = model.evaluate_R2adj(X_test, y_test, y_pred)
    baseline_rmse = np.sqrt(np.mean((y_test - y_pred) ** 2))
    
    print(f"--- Baseline Evaluation (All 16 Sensors): Adj R² = {baseline_r2:.4f}, RMSE = {baseline_rmse:.4f} ---\n")
    print(f"--- Starting Iterative Sensor Elimination ---")
    
    current_best_r2 = baseline_r2
    
    while len(remaining_sensors) > 1:
        iteration_r2_results = {}
        iteration_rmse_results = {}
        
        print(f"\nEvaluating elimination options within remaining set: {remaining_sensors}")
        
        for sensor_id in remaining_sensors:
            sensors_to_keep = [s for s in remaining_sensors if s != sensor_id]
            cols_to_keep = sensors_to_keep + global_indices
            
            X_tr_sub = X_train[:, cols_to_keep]
            X_te_sub = X_test[:, cols_to_keep]
            
            # 2. Re-train sub-configurations with identical tuning setups
            model = MLPModel(**adam_config)
            model.fit(X_tr_sub, y_train)
            y_pred = model.predict(X_te_sub, LPF=False)
            
            r2 = model.evaluate_R2adj(X_te_sub, y_test, y_pred)
            rmse = np.sqrt(np.mean((y_test - y_pred) ** 2))
            
            iteration_r2_results[sensor_id] = r2
            iteration_rmse_results[sensor_id] = rmse
            
            # Print the results for this specific dropped sensor
            print(f"  -> Temporarily dropping Sensor {sensor_id:2d} | Adj R² = {r2:.4f}, RMSE = {rmse:.4f}")
            
        best_sensor_to_drop = max(iteration_r2_results, key=iteration_r2_results.get)
        new_best_r2 = iteration_r2_results[best_sensor_to_drop]
        corresponding_rmse = iteration_rmse_results[best_sensor_to_drop]
        
        print("-" * 60)
        if new_best_r2 >= current_best_r2:
            print(f"DECISION: Dropping Sensor {best_sensor_to_drop} IMPROVED/MAINTAINED: Adj R² = {new_best_r2:.4f}, RMSE = {corresponding_rmse:.4f}")
            current_best_r2 = new_best_r2
            remaining_sensors.remove(best_sensor_to_drop)
        else:
            print(f"DECISION: Dropping Sensor {best_sensor_to_drop} degraded performance from {current_best_r2:.4f} to {new_best_r2:.4f}. Terminating.")
            break
            
    return remaining_sensors

if __name__ == "__main__":
    output_type = "angle"
    base_path = Path(__file__).resolve().parents[3] / "Data" / "WristOscillations_MMG" / "MMG_Dataset1"
    
    # 1. Load Data
    X_train, y_train = get_data(str(base_path / "Train"), output_type)
    X_test, y_test = get_data(str(base_path / "Test"), output_type)

    # 2. Execute backward feature selection wrapper
    optimal_set = run_iterative_elimination(X_train, X_test, y_train, y_test)
    print(f"\nFinal optimal sensor set: {optimal_set}")