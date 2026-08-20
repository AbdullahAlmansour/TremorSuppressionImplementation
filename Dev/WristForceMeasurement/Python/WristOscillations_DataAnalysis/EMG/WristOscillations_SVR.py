import glob
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, lfilter
from sklearn.svm import SVR
from sklearn.metrics import r2_score
import joblib

# Local imports
from WristOscillationsData import WristOscillationsData


class SVRModel:
    """
    A wrapper class for the Support Vector Regression (SVR) model.
    Includes methods for fitting, prediction (with optional low-pass filtering), 
    and evaluation.
    """
    def __init__(self, kernel='rbf', C=0.1, epsilon=0.1):
        self.model = SVR(kernel=kernel, C=C, epsilon=epsilon)

    def fit(self, X, y):
        """Fits the SVR model to the training data."""
        self.model.fit(X, y)

    def predict(self, X, LPF=False, fs=500.0, fc=2.0, order=1):
        """
        Predicts output from the input features X.
        Optionally applies a Butterworth low-pass filter (LPF) to smooth the predictions.
        """
        y_pred = self.model.predict(X)

        if LPF:
            nyquist = 0.5 * fs
            normal_cutoff = fc / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            y_pred = lfilter(b, a, y_pred)

        return y_pred
    
    def evaluate_R2adj(self, X, y, y_pred):
        """Calculates the adjusted R-squared metric to evaluate model performance."""
        r2 = r2_score(y, y_pred)
        n = len(y)
        p = X.shape[1]
        r2adj = 1 - (1 - r2) * (n - 1) / (n - p - 1)
        return r2adj


def objects_list(directory, output_type, excluded_channels=None, limit_files=False, files_no=2):
    """
    Reads CSV files and instantiates data objects, dynamically excluding specified channels.
    Includes logic to limit the number of processed files to manage SVR training times.
    """
    if excluded_channels is None:
        excluded_channels = []
        
    csv_files = sorted(glob.glob(str(Path(directory) / "*.csv")))
    objects = [] 
    objects_no = 0
    
    for file in csv_files:
        objects_no += 1
        if limit_files and (objects_no > files_no):
            break
            
        obj = WristOscillationsData(
            file,
            output_type=output_type,
            rolling_window=0.2,  # Aligned with the optimal 200ms temporal window
            fs=500,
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
        t.append((obj.time + offset).reshape(-1, 1))
        offset += obj.time[-1] - obj.time[0]

    X_all = np.vstack(X)
    y_all = np.vstack(y).reshape(-1) 
    t_all = np.vstack(t).reshape(-1) 

    return X_all, y_all, t_all


def RMSE(x, y):
    """Calculates the Root Mean Square Error between predicted and actual arrays."""
    return np.sqrt(np.mean((y - x)**2))


if __name__ == "__main__":
    # --- Configuration Parameters ---
    output_type = "angle"
    retrain, overwrite = True, True  # Control flags for model training and saving
    
    # Filter settings for predictions
    LPF = True  # Aligned with MLP methodology
    fc = 10.0
    order = 1
    
    dataset_name = "EMG_Dataset3"
    # Resolve project root by navigating up three parent directories from this script
    project_root = Path(__file__).resolve().parents[3]
    csv_directory = str(project_root / "Data" / "WristOscillations_EMG" / dataset_name)

    # --- Data Loading Process ---
    train_directory = str(Path(csv_directory) / "Train")
    test_directory = str(Path(csv_directory) / "Test")
    
    # Import datasets with file limits to constrain training duration
    Train_list = objects_list(train_directory, output_type=output_type, limit_files=True, files_no=3)
    Test_list = objects_list(test_directory, output_type=output_type, limit_files=True, files_no=1)
    
    X_train, y_train, t_train = concatenate_objects(Train_list)    
    X_test, y_test, t_test = concatenate_objects(Test_list)

    print(f"Shape of y_train: {y_train.shape}")
    print(f"Shape of y_test: {y_test.shape}")
    
    # --- Model Training Process ---
    model_filename = str(project_root / "Models" / f"SVR_EMG_{output_type}.joblib")
    
    if not retrain:
        SVR = joblib.load(model_filename)
        print("Loaded pre-trained model.")
    else:
        print("Started training SVR model...")
        SVR = SVRModel(kernel='rbf', C=0.01, epsilon=1e-1)  # Adjusted hyperparameters for better performance
        SVR.fit(X_train, y_train)
        print("Done training.")
        
        if overwrite:
            joblib.dump(SVR, model_filename)

    # --- Prediction and Evaluation ---
    y_pred_train = SVR.predict(X_train, LPF=LPF, fc=fc, order=order)
    y_pred_test = SVR.predict(X_test, LPF=LPF, fc=fc, order=order)    

    r2adj_train = SVR.evaluate_R2adj(X=X_train, y=y_train, y_pred=y_pred_train)
    r2adj_test = SVR.evaluate_R2adj(X=X_test, y=y_test, y_pred=y_pred_test)
    RMSE_train = RMSE(y_pred_train, y_train)
    RMSE_test = RMSE(y_pred_test, y_test)
    
    print(f"Training Data | Adjusted R² = {r2adj_train:.4f} | RMSE = {RMSE_train:.4f}")
    print(f"Testing Data  | Adjusted R² = {r2adj_test:.4f} | RMSE = {RMSE_test:.4f}")

    # --- Visualisation ---
    figure_name = f"SVR_{output_type}_Predictions"
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))
    
    # Training plot
    axs[0].plot(t_train, y_train, label="Actual values", color='blue')
    axs[0].plot(t_train, y_pred_train, label="Predicted values", color='red')
    axs[0].set_title(f"SVR {output_type.capitalize()} Predictions - Train Data: R2adj = {r2adj_train:.4f}")
    axs[0].set_xlabel("Time (s)")
    axs[0].set_ylabel(output_type.capitalize())
    axs[0].legend()
    axs[0].grid()
    
    # Testing plot
    axs[1].plot(t_test, y_test, label="Actual values", color='blue')
    axs[1].plot(t_test, y_pred_test, label="Predicted values", color='red')
    axs[1].set_title(f"SVR {output_type.capitalize()} Predictions - Test Data: R2adj = {r2adj_test:.4f}")
    axs[1].set_xlabel("Time (s)")
    axs[1].set_ylabel(output_type.capitalize())
    axs[1].legend()
    axs[1].grid()
    
    plt.tight_layout()
    # plt.savefig(f"Figures/{figure_name}.svg", dpi=200)
    plt.show()