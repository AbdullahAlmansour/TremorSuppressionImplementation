import os
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import joblib
from pathlib import Path
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
from scipy.signal import butter, filtfilt

from WristOscillationsDataMMG import WristOscillationsDataMMG


class MLPModel:
    def __init__(self, hidden_layer_sizes=(100,), activation='relu', solver='adam', max_iter=200, alpha=0.001):
        self.model = MLPRegressor(hidden_layer_sizes=hidden_layer_sizes, activation=activation, 
                                  solver=solver, max_iter=max_iter, alpha=alpha, random_state=42)

    def fit(self, X, y):
        self.model.fit(X, y)

    def predict(self, X, LPF=False, fs=1000.0, fc=2.0, order=6):
        y_pred = self.model.predict(X)
        if LPF:
            cutoff_freq = fc
            nyquist = 0.5 * fs
            normal_cutoff = cutoff_freq / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            y_pred = filtfilt(b, a, y_pred)
        return y_pred
    
    def evaluate_R2adj(self, X, y, y_pred):
        r2 = r2_score(y, y_pred)
        n = len(y)
        p = X.shape[1]
        r2adj = 1 - (1 - r2) * (n - 1) / (n - p - 1)
        return r2adj


def objects_list(directory, output_type):
    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    objects = [] 
    for file in csv_files:
        obj = WristOscillationsDataMMG(file, output_type=output_type, rolling_window=1.0, normalise=True)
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
    return np.vstack(X), np.vstack(y).reshape(-1), np.vstack(t).reshape(-1)


def RMSE(x, y):
    return np.sqrt(np.mean((y - x)**2))


if __name__ == "__main__":
    output_type = "angle"
    LPF = True 
    fc = 5.0
    order = 1
    
    dataset_name = "MMG_Dataset1"
    train_directory = str(Path(__file__).resolve().parents[3] / "Data" / "WristOscillations_MMG" / dataset_name / "Train")
    test_directory = str(Path(__file__).resolve().parents[3] / "Data" / "WristOscillations_MMG" / dataset_name / "Test")

    # Loading data
    Train_list = objects_list(train_directory, output_type=output_type)
    Test_list = objects_list(test_directory, output_type=output_type)
    X_train, y_train, t_train = concatenate_objects(Train_list)    
    X_test, y_test, t_test = concatenate_objects(Test_list)

    # Range of neuron counts to validate (e.g., sweeping from 2 to 20 neurons)
    neuron_configurations = [2, 4, 6]
    results = []

    print(f"--- Sweeping Single-Layer Neuron Architecture Configs ---")
    
    for N in neuron_configurations:
        # Initialise configuration with fixed solver settings
        MLP = MLPModel(hidden_layer_sizes=(N,N), activation='relu', solver='lbfgs', max_iter=10000, alpha=1e-3)
        MLP.fit(X_train, y_train)
        
        # Performance Evaluation Metrics Generation
        y_pred_train = MLP.predict(X_train, LPF=LPF, fc=fc, order=order)
        y_pred_test = MLP.predict(X_test, LPF=LPF, fc=fc, order=order)
        
        r2adj_train = MLP.evaluate_R2adj(X_train, y_train, y_pred_train)
        r2adj_test = MLP.evaluate_R2adj(X_test, y_test, y_pred_test)
        
        rmse_train = RMSE(y_pred_train, y_train)
        rmse_test = RMSE(y_pred_test, y_test)
        
        results.append({
            "Neurons": N,
            "Train_R2adj": r2adj_train,
            "Test_R2adj": r2adj_test,
            "Train_RMSE": rmse_train,
            "Test_RMSE": rmse_test
        })
        
        print(f"Neurons: {N:2d} | Train R²_adj: {r2adj_train:.4f}, RMSE: {rmse_train:.4f} | Test R²_adj: {r2adj_test:.4f}, RMSE: {rmse_test:.4f}")

    # Convert results into a Pandas Dataframe for ease of reading
    df_results = pd.DataFrame(results)

    # Plot results across the hyperparameter space
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Subplot 1: Adjusted R^2 Comparison
    ax1.plot(df_results["Neurons"], df_results["Train_R2adj"], 'o-', label="Train", color='tab:blue')
    ax1.plot(df_results["Neurons"], df_results["Test_R2adj"], 's--', label="Test", color='tab:orange')
    ax1.set_title("Adjusted $R^2$ vs. Hidden Layer Neurons")
    ax1.set_xlabel("Number of Neurons")
    ax1.set_ylabel("Adjusted $R^2$")
    ax1.grid(True)
    ax1.legend()

    # Subplot 2: RMSE Comparison
    ax2.plot(df_results["Neurons"], df_results["Train_RMSE"], 'o-', label="Train", color='tab:blue')
    ax2.plot(df_results["Neurons"], df_results["Test_RMSE"], 's--', label="Test", color='tab:orange')
    ax2.set_title("RMSE vs. Hidden Layer Neurons")
    ax2.set_xlabel("Number of Neurons")
    ax2.set_ylabel("RMSE")
    ax2.grid(True)
    ax2.legend()

    plt.tight_layout()
    plt.show()