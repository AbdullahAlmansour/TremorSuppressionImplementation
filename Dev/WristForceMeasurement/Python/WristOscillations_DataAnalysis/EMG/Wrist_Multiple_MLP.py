import os
import glob
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import butter, lfilter
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
import joblib

# Local imports
from WristOscillationsData import WristOscillationsData


class MLPModel:
    """
    A wrapper class for the Multi-layer Perceptron (MLP) Neural Network Regressor.
    """
    def __init__(self, hidden_layer_sizes=(100,), activation='relu', solver='adam', max_iter=200, alpha=0.001):
        self.model = MLPRegressor(
            hidden_layer_sizes=hidden_layer_sizes, 
            activation=activation, 
            solver=solver, 
            max_iter=max_iter, 
            alpha=alpha, 
            random_state=42
        )

    def fit(self, X, y):
        self.model.fit(X, y)

    def predict(self, X, LPF=False, fs=500.0, fc=2.0, order=6):
        y_pred = self.model.predict(X)
        if LPF:
            cutoff_freq = fc
            fs = 500  
            nyquist = 0.5 * fs
            normal_cutoff = cutoff_freq / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            # Causal filtering to avoid phase distortion
            y_pred = lfilter(b, a, y_pred)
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


def RMSE(x, y):
    return np.sqrt(np.mean((y - x)**2))


if __name__ == "__main__":
    # Configuration parameters
    output_type = "angle"
    LPF = False 
    fc = 2.0
    order = 1
    
    # Define datasets and establish base directory paths
    dataset_name = "EMG_Dataset3"
    project_root = Path(__file__).resolve().parents[3]
    csv_directory = str(project_root / "Data" / "WristOscillations_EMG" / dataset_name)

    # --- Data Loading Process ---
    train_directory = str(Path(csv_directory) / "Train")
    test_directory = str(Path(csv_directory) / "Test")
    
    Train_list = objects_list(train_directory, output_type=output_type)
    Test_list = objects_list(test_directory, output_type=output_type)
    
    X_train, y_train, t_train = concatenate_objects(Train_list)    
    X_test, y_test, t_test = concatenate_objects(Test_list)

    # --- Hyperparameter Tuning: Neuron Variations ---
    neuron_configs = [2, 4, 8, 16, 32, 64]
    test_r2adj_results = []
    
    print(f"--- MLP Hyperparameter Tuning: Evaluating Test Adjusted R² ---")
    
    for N in neuron_configs:
        # Assuming dual-hidden layers (N, N) as per your previous architecture
        print(f"Training architecture with hidden layers: ({N}, {N}, {N})...", end=" ", flush=True)
        
        MLP = MLPModel(
            hidden_layer_sizes=(N,N,N), 
            activation='relu', 
            solver='adam', 
            max_iter=5000, 
            alpha=1e-3
        )
        
        # Fit and predict
        MLP.fit(X_train, y_train)
        y_pred_test = MLP.predict(X_test, LPF=LPF, fc=fc, order=order)
        y_pred_train = MLP.predict(X_train, LPF=LPF, fc=fc, order=order)

        # Filter the predictions if LPF is enabled
        if LPF:
            cutoff_freq = fc
            nyquist = 0.5 * 500.0  
            normal_cutoff = cutoff_freq / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            y_pred_test = lfilter(b, a, y_pred_test)
    
        # Evaluate
        r2adj_train = MLP.evaluate_R2adj(X=X_train, y=y_train, y_pred=y_pred_train)
        r2adj_test = MLP.evaluate_R2adj(X=X_test, y=y_test, y_pred=y_pred_test)


        test_r2adj_results.append(r2adj_test)
    

        print(f"Train R²_adj = {r2adj_train:.4f}, RMSE = {RMSE(y_pred_train, y_train):.4f}", end=" | ", flush=True)
        print(f"Test R²_adj = {r2adj_test:.4f}, RMSE = {RMSE(y_pred_test, y_test):.4f}")

    # --- Visualisation of Tuning Results ---
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(neuron_configs, test_r2adj_results, marker='o', linestyle='-', color='b', linewidth=2)
    
    ax.set_title(f"MLP Test Performance vs. Hidden Layer Capacity ({output_type.capitalize()} Estimation)")
    ax.set_xlabel("Number of Neurons per Layer (N, N)")
    ax.set_ylabel("Testing Adjusted R²")
    ax.set_xticks(neuron_configs)
    ax.grid(True, linestyle='--', alpha=0.7)
    
    # Annotate points with their values
    for x, y in zip(neuron_configs, test_r2adj_results):
        ax.annotate(f"{y:.4f}", (x, y), textcoords="offset points", xytext=(0,10), ha='center')

    plt.tight_layout()
    plt.show()