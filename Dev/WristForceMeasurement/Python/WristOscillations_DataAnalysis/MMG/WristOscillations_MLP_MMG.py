from WristOscillationsDataMMG import WristOscillationsDataMMG
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
from scipy.signal import butter, lfilter
from pathlib import Path
import matplotlib.pyplot as plt
import joblib
from pathlib import Path
import os
import glob
import pandas as pd
import numpy as np
        
class MLPModel:
    def __init__(self, hidden_layer_sizes=(100,), activation='relu', solver='adam', max_iter=200, alpha=0.001):
        self.model = MLPRegressor(hidden_layer_sizes=hidden_layer_sizes, activation=activation, solver=solver, max_iter=max_iter, alpha=alpha, random_state=42)

    def fit(self, X, y):
        self.model.fit(X, y)

    def predict(self, X, LPF = False, fs = 1000.0, fc = 2.0, order = 6):
        y_pred = self.model.predict(X)

        # Filter the prediction
        if LPF:
            cutoff_freq = fc
            fs = 1000.0  # Sampling frequency
            nyquist = 0.5 * fs
            normal_cutoff = cutoff_freq / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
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
        obj = WristOscillationsDataMMG(
            file,
            output_type=output_type,
            rolling_window=0.1,
            normalise=True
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
    output_type = "angle"
    retrain, overwrite = False, False
    LPF = False 
    fc = 20.0
    order = 1
    
    # Directory of train/test data
    # dataset_name = "MMG_Dataset1"
    dataset_name = "MMG_Dataset1"
    csv_directory = str(Path(__file__).resolve().parents[3] / "Data" / "WristOscillations_MMG" / dataset_name)

    # Loading data
    ## Specify directory of train and test data
    train_directory = str(Path(__file__).resolve().parents[3] / "Data" / "WristOscillations_MMG" / dataset_name / "Train" )
    test_directory = str(Path(__file__).resolve().parents[3] / "Data" / "WristOscillations_MMG" / dataset_name / "Test" )

    ## Import each dataset into a data object in a full list 
    Train_list = objects_list(train_directory, output_type=output_type)
    Test_list = objects_list(test_directory, output_type=output_type)

    ## Extract X, y and t from the data objects, concatenated in one
    X_train, y_train, t_train = concatenate_objects(Train_list)    
    X_test, y_test, t_test = concatenate_objects(Test_list)

    # Learning model: Multi-layer Perceptron (MLP) NN Regression
    ## Models path
    model_filename = str(Path(__file__).resolve().parents[3] / "Models" / ("MLP_MMG" + output_type + ".joblib"))
    ## Retrain/overwrite
    if not retrain:
        MLP = joblib.load(model_filename)
    else:
        N = 4
        MLP = MLPModel(hidden_layer_sizes=(N,N,N), activation='relu', solver='adam', max_iter=10000, alpha=1e-3)
        MLP.fit(X_train, y_train)
        if overwrite:
            joblib.dump(MLP, model_filename)
    
    ## Predict using the learned model
    y_pred_train = MLP.predict(X_train, LPF=LPF, fc=fc, order=order)
    y_pred_test = MLP.predict(X_test, LPF=LPF, fc=fc, order=order)

    ## Evaluate the model
    r2adj_train = MLP.evaluate_R2adj(X = X_train, y = y_train, y_pred = y_pred_train)
    r2adj_test = MLP.evaluate_R2adj(X = X_test, y = y_test, y_pred = y_pred_test)
    RMSE_train = RMSE(y_pred_train, y_train)
    RMSE_test = RMSE(y_pred_test, y_test)
    print(f"Training Data | Adjusted R² = {r2adj_train:.4f} | RMSE = {RMSE_train}")
    print(f"Testing Data | Adjusted R² = {r2adj_test:.4f} | RMSE = {RMSE_test}")

    # Plot
    plt.figure(figsize=(12, 6))
    plt.subplot(2, 1, 1)
    plt.plot(t_train, y_train, label="Ground Truth", color='black')
    plt.plot(t_train, y_pred_train, label="MLP Prediction", color='orange', alpha=0.7)
    plt.title("Training Data: True vs Predicted")
    plt.xlabel("Time (s)")
    plt.ylabel("Normalised Force")
    plt.legend(loc='upper right') # Fixed here
    plt.grid()

    plt.subplot(2, 1, 2)
    plt.plot(t_test, y_test, label="Ground Truth", color='black')
    plt.plot(t_test, y_pred_test, label="MLP Prediction", color='orange', alpha=0.7)
    plt.title("Testing Data: True vs Predicted")
    plt.xlabel("Time (s)")
    plt.ylabel("Normalised Force")
    plt.legend(loc='upper right') # Fixed here
    plt.grid()

    plt.tight_layout()
    plt.show()

    # Zoom in view between 35 and 45 in the testing data, and between 135 and 145 in the training data
    plt.figure(figsize=(12, 6))

    plt.subplot(2, 1, 1)
    plt.plot(t_train, y_train, label="Ground Truth", color='black')
    plt.plot(t_train, y_pred_train, label="MLP Prediction", color='orange', alpha=0.7)
    plt.xlim(135, 145)
    plt.title("Training Data: MLP Prediction vs Ground Truth (Zoomed In View)")
    plt.xlabel("Time (s)")
    plt.ylabel("Normalised Force")
    # Fixed: Use loc='upper right' instead of passing the string as a positional argument

    plt.grid()

    plt.subplot(2, 1, 2)
    plt.plot(t_test, y_test, label="Ground Truth", color='black')
    plt.plot(t_test, y_pred_test, label="MLP Prediction", color='orange', alpha=0.7)
    plt.xlim(35, 45)
    plt.title("Testing Data: MLP Prediction vs Ground Truth (Zoomed In View)")
    plt.xlabel("Time (s)")
    plt.ylabel("Normalised Force")
    # Fixed: Use loc='upper right'

    plt.grid()

    plt.tight_layout()
    plt.show()

    # Save the results to a CSV file
    results_df = pd.DataFrame({
        "Time": t_test,
        "True_Angle": y_test,
        "Predicted_Angle": y_pred_test
    })
    results_csv_path = str(Path(__file__).resolve().parents[3] / ("MLP_MMG_" + output_type + "_results.csv"))
    results_df.to_csv(results_csv_path, index=False)
    print(f"Results saved to {results_csv_path}")
