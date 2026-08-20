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
    Includes methods for fitting, prediction (with optional low-pass filtering), 
    and evaluation.
    """
    def __init__(self, hidden_layer_sizes=(100,), activation='relu', solver='adam', max_iter=200, alpha=0.001):
        # Initialise the MLPRegressor with specified hyperparameters.
        # Note: 'relu' is utilised here as a smooth approximation/hyperbolic smoothing function.
        self.model = MLPRegressor(
            hidden_layer_sizes=hidden_layer_sizes, 
            activation=activation, 
            solver=solver, 
            max_iter=max_iter, 
            alpha=alpha, 
            random_state=42
        )

    def fit(self, X, y):
        """Fits the MLP model to the training data."""
        self.model.fit(X, y)

    def predict(self, X, LPF=False, fs=500.0, fc=2.0, order=6):
        """
        Predicts output from the input features X.
        Optionally applies a Butterworth low-pass filter (LPF) to smooth the predictions.
        """
        y_pred = self.model.predict(X)

        # Apply zero-phase low-pass filtering to the prediction if requested
        if LPF:
            cutoff_freq = fc
            fs = 500  # Sampling frequency in Hz
            nyquist = 0.5 * fs
            normal_cutoff = cutoff_freq / nyquist
            # Generate Butterworth filter coefficients
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            # Apply forward-backward filter for zero phase distortion
            y_pred = lfilter(b, a, y_pred)

        return y_pred
    
    def evaluate_R2adj(self, X, y, y_pred):
        """Calculates the adjusted R-squared metric to evaluate model performance."""
        r2 = r2_score(y, y_pred)
        n = len(y)
        p = X.shape[1]
        # Adjusted R-squared formula
        r2adj = 1 - (1 - r2) * (n - 1) / (n - p - 1)
        return r2adj


def objects_list(directory, output_type, excluded_channels=None):
    """
    Reads all CSV files in a given directory and instantiates 
    WristOscillationsData objects for each file.
    """
    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    objects = [] 
    
    for file in csv_files:
        # Initialise data object with a 200ms rolling window
        obj = WristOscillationsData(
            file,
            output_type=output_type,
            rolling_window=0.2,
            excluded_channels=excluded_channels
        )
        objects.append(obj)

    return objects


def concatenate_objects(objects):
    """
    Concatenates the feature matrices (X), target arrays (y), 
    and continuous time vectors (t) across multiple data objects.
    """
    if not objects:
        return None, None, None

    X, y, t = [], [], []
    offset = 0

    for obj in objects:
        X.append(obj.X)
        y.append(obj.y.reshape(-1, 1))
        
        # Adjust time array to maintain continuity across datasets
        t.append((obj.time + offset).reshape(-1, 1))
        offset += obj.time[-1] - obj.time[0]

    # Vertically stack all arrays and flatten y and t
    X_all = np.vstack(X)
    y_all = np.vstack(y).reshape(-1) 
    t_all = np.vstack(t).reshape(-1) 

    return X_all, y_all, t_all


def RMSE(x, y):
    """Calculates the Root Mean Square Error between predicted and actual arrays."""
    return np.sqrt(np.mean((y - x)**2))


if __name__ == "__main__":
    # Configuration parameters
    output_type = "angle"
    retrain, overwrite = False, False
    
    # Filter settings for predictions
    LPF = True 
    fc = 10.0
    order = 1

    # Excluded channels: 5 and 6 (Corresponding to index 4 and 5) are removed due to noise and artefacts in the EMG data
    # excluded_channels = [4, 5]
    excluded_channels = []  # No channels excluded for this analysis
    
    # Define datasets and establish base directory paths
    dataset_name = "EMG_Dataset3"
    # Resolve project root by navigating up two parent directories from this script
    project_root = Path(__file__).resolve().parents[3]
    csv_directory = str(project_root / "Data" / "WristOscillations_EMG" / dataset_name)

    # --- Data Loading Process ---
    # Specify directories for training and testing data splits
    train_directory = str(Path(csv_directory) / "Train")
    test_directory = str(Path(csv_directory) / "Test")
    
    # Import each dataset into a fully populated list of data objects
    Train_list = objects_list(train_directory, output_type=output_type, excluded_channels=excluded_channels)
    Test_list = objects_list(test_directory, output_type=output_type, excluded_channels=excluded_channels)
    
    # Extract and concatenate X (features), y (targets), and t (time) from the data objects
    X_train, y_train, t_train = concatenate_objects(Train_list)    
    X_test, y_test, t_test = concatenate_objects(Test_list)

    # --- Model Training Process ---
    # Define Multi-layer Perceptron (MLP) Neural Network path
    model_filename = str(project_root / "Models" / f"MLP_EMG_{output_type}.joblib")
    
    if not retrain:
        # Load pre-trained model from disk
        MLP = joblib.load(model_filename)
    else:
        # Initialise new model architecture
        N = 4
        MLP = MLPModel(
            hidden_layer_sizes=(N, N), 
            activation='relu',  
            solver='lbfgs', 
            max_iter=5000, 
            alpha=1e-3
        )
        # Shape of X and y for debugging
        print(f"Shape of X_train: {X_train.shape}, Shape of y_train: {y_train.shape}")
        print(f"Shape of X_test: {X_test.shape}, Shape of y_test: {y_test.shape}")

        # Train the model
        MLP.fit(X_train, y_train)
        
        # Save model if overwrite flag is enabled
        if overwrite:
            joblib.dump(MLP, model_filename)
    
    # --- Prediction and Evaluation ---
    # Generate predictions using the learned model (with optional LPF)
    y_pred_train = MLP.predict(X_train, LPF=LPF, fc=fc, order=order)
    y_pred_test = MLP.predict(X_test, LPF=LPF, fc=fc, order=order)

    # Compute evaluation metrics
    r2adj_train = MLP.evaluate_R2adj(X=X_train, y=y_train, y_pred=y_pred_train)
    r2adj_test = MLP.evaluate_R2adj(X=X_test, y=y_test, y_pred=y_pred_test)
    RMSE_train = RMSE(y_pred_train, y_train)
    RMSE_test = RMSE(y_pred_test, y_test)
    
    print(f"Training Data | Adjusted R² = {r2adj_train:.4f} | RMSE = {RMSE_train}")
    print(f"Testing Data | Adjusted R² = {r2adj_test:.4f} | RMSE = {RMSE_test}")

    # --- Visualisation ---
    # Plot the actual and predicted measurements from training and testing data
    Figures_directions = "Figures"
    figure_name = f"MLP_{output_type}_Predictions"
    
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))
    
    # Training plot
    axs[0].plot(y_train, label="Actual values", color='blue')
    axs[0].plot(y_pred_train, label="Predicted values", color='red')
    axs[0].set_title(f"MLP {output_type} Predictions - Train Data: R2adj = {r2adj_train:.4f}")
    axs[0].set_xlabel("Time (s)")
    axs[0].set_ylabel(output_type)
    axs[0].legend()
    axs[0].grid()
    
    # Testing plot
    axs[1].plot(y_test, label="Actual values", color='blue')
    axs[1].plot(y_pred_test, label="Predicted values", color='red')
    axs[1].set_title(f"MLP {output_type} Predictions - Test Data: R2adj = {r2adj_test:.4f}")
    axs[1].set_xlabel("Time (s)")
    axs[1].set_ylabel(output_type)
    axs[1].legend()
    axs[1].grid()
    
    plt.tight_layout()
    # plt.savefig(f"Figures/{figure_name}.svg", dpi=200)
    plt.show()