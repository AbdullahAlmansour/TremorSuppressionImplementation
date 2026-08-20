import os
import glob
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import butter, lfilter
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score

# Local imports
from WristOscillationsData import WristOscillationsData


class MLPModel:
    """
    A wrapper class for the Multi-layer Perceptron (MLP) Neural Network Regressor.
    """
    def __init__(self, hidden_layer_sizes=(4, 4), activation='relu', solver='adam', max_iter=5000, alpha=1e-3):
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

    def predict(self, X, LPF=False, fs=500.0, fc=2.0, order=1):
        y_pred = self.model.predict(X)

        if LPF:
            nyquist = 0.5 * fs
            normal_cutoff = fc / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            y_pred = lfilter(b, a, y_pred)

        return y_pred
    
    def evaluate_R2adj(self, X, y, y_pred):
        r2 = r2_score(y, y_pred)
        n = len(y)
        p = X.shape[1]
        r2adj = 1 - (1 - r2) * (n - 1) / (n - p - 1)
        return r2adj


def objects_list(directory, output_type, excluded_channels=None):
    """
    Reads CSV files and instantiates data objects, dynamically excluding specified channels.
    """
    if excluded_channels is None:
        excluded_channels = []
        
    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    objects = [] 
    
    for file in csv_files:
        obj = WristOscillationsData(
            file,
            output_type=output_type,
            rolling_window=0.2,  # Corrected for optimal temporal feature extraction
            fs=500,
            excluded_channels=excluded_channels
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
    # --- Configuration Parameters ---
    output_type = "angle"
    LPF = False 
    fc = 2.0
    order = 1
    
    dataset_name = "EMG_Dataset3"
    project_root = Path(__file__).resolve().parents[3]
    csv_directory = str(project_root / "Data" / "WristOscillations_EMG" / dataset_name)
    train_directory = str(Path(csv_directory) / "Train")
    test_directory = str(Path(csv_directory) / "Test")

    # Tracking arrays for sequential selection
    remaining_channels = list(range(8))
    excluded_channels = []
    
    history_n_channels = []
    history_r2 = []
    history_dropped = []

    # --- 1. Establish the Baseline (All 8 channels) ---
    print("--- Calculating Baseline Performance (8 Channels) ---")
    Train_base = objects_list(train_directory, output_type=output_type, excluded_channels=[])
    Test_base = objects_list(test_directory, output_type=output_type, excluded_channels=[])
    
    X_train_base, y_train_base, _ = concatenate_objects(Train_base)    
    X_test_base, y_test_base, _ = concatenate_objects(Test_base)
    
    MLP_base = MLPModel(solver = 'adam', hidden_layer_sizes=(4, 4), max_iter=5000)
    MLP_base.fit(X_train_base, y_train_base)
    y_pred_base = MLP_base.predict(X_test_base, LPF=LPF, fc=fc, order=order)
    baseline_r2adj = MLP_base.evaluate_R2adj(X_test_base, y_test_base, y_pred_base)
    
    print(f"Baseline Test R²_adj: {baseline_r2adj:.4f} , RMSE: {RMSE(y_pred_base, y_test_base):.4f}")
    
    history_n_channels.append(8)
    history_r2.append(baseline_r2adj)
    history_dropped.append("None")

    # --- 2. Sequential Backward Selection Loop ---
    print("--- Executing Sequential Channel Elimination ---")
    
    while len(remaining_channels) > 1:
        best_r2_this_step = -np.inf
        channel_to_drop_this_step = None
        
        step = 8 - len(remaining_channels) + 1
        print(f"\n[Step {step}] Testing removal of 1 channel from the remaining {len(remaining_channels)}: {remaining_channels}")
        
        for ch in remaining_channels:
            test_excluded = excluded_channels + [ch]
            print(f"  Testing without Ch {ch}...", end=" ", flush=True)
            
            # Load data with the specific channel excluded
            Train_list = objects_list(train_directory, output_type=output_type, excluded_channels=test_excluded)
            Test_list = objects_list(test_directory, output_type=output_type, excluded_channels=test_excluded)
            
            X_train, y_train, _ = concatenate_objects(Train_list)    
            X_test, y_test, _ = concatenate_objects(Test_list)
            
            # Train and evaluate
            MLP = MLPModel(solver = 'adam', hidden_layer_sizes=(4, 4), max_iter=5000)
            MLP.fit(X_train, y_train)
            y_pred = MLP.predict(X_test, LPF=LPF, fc=fc, order=order)
            r2adj = MLP.evaluate_R2adj(X_test, y_test, y_pred)
            
            print(f"R²_adj = {r2adj:.4f}, RMSE = {RMSE(y_pred, y_test):.4f}")
            
            # Track the channel whose removal yields the highest performance
            if r2adj > best_r2_this_step:
                best_r2_this_step = r2adj
                channel_to_drop_this_step = ch
                
        # Permanently drop the worst performing channel for the next iteration
        remaining_channels.remove(channel_to_drop_this_step)
        excluded_channels.append(channel_to_drop_this_step)
        
        history_n_channels.append(len(remaining_channels))
        history_r2.append(best_r2_this_step)
        history_dropped.append(str(channel_to_drop_this_step))
        
        print(f">> Result: Permanently dropping Channel {channel_to_drop_this_step}. Current best R²_adj: {best_r2_this_step:.4f}")

    print(f"\n--- Elimination Complete ---")
    print(f"Final remaining channel: {remaining_channels[0]}")
    print(f"Order of elimination: {excluded_channels}")

    # --- 3. Visualisation of the Elimination Trajectory ---
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Plot the performance curve
    ax.plot(history_n_channels, history_r2, marker='o', linestyle='-', color='#d62728', linewidth=2, markersize=8)
    
    # Invert the x-axis so it reads left-to-right from 8 channels down to 1
    ax.invert_xaxis()
    
    # Formatting and aesthetics
    ax.set_title(f'Sequential Backward Selection: Channel Elimination Trajectory\n(Target: {output_type.capitalize()})', fontsize=14, pad=15)
    ax.set_xlabel('Number of Active Channels Remaining', fontsize=12)
    ax.set_ylabel('Adjusted R²', fontsize=12)
    ax.set_xticks(history_n_channels)
    
    # Dynamically scale the y-axis to focus on the performance changes
    y_min = min(history_r2)
    y_max = max(history_r2)
    ax.set_ylim([y_min - 0.05, y_max + 0.05])
    
    # Annotate the graph to show which channel was dropped at each step
    for i, txt in enumerate(history_dropped):
        if txt != "None":
            # Offset the text slightly above the data point
            ax.annotate(f'-Ch {txt}', 
                        xy=(history_n_channels[i], history_r2[i]), 
                        xytext=(0, 10), 
                        textcoords='offset points', 
                        ha='center', fontsize=10, fontweight='bold', color='#1f77b4')

    ax.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    # plt.savefig(f'Channel_Elimination_Trajectory_{output_type}.svg', format='svg', dpi=300)
    plt.show()



    # WITH LBFGS SOLVER
    #       Testing without Ch 0... R²_adj = 0.7824, RMSE = 0.2322
    #   Testing without Ch 1... R²_adj = 0.8186, RMSE = 0.2120
    #   Testing without Ch 2... R²_adj = 0.7815, RMSE = 0.2326
    #   Testing without Ch 3... R²_adj = 0.8193, RMSE = 0.2116
    #   Testing without Ch 4... R²_adj = 0.8148, RMSE = 0.2142
    #   Testing without Ch 5... R²_adj = 0.8107, RMSE = 0.2166
    #   Testing without Ch 6... R²_adj = 0.7863, RMSE = 0.2301
    #   Testing without Ch 7... R²_adj = 0.8030, RMSE = 0.2209