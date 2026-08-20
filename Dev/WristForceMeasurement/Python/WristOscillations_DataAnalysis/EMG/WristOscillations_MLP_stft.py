from Python.WristOscillations_DataAnalysis.EMG.WristOscillationsData_stft import WristOscillationsData_stft
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
from scipy.signal import butter, filtfilt
from pathlib import Path
import matplotlib.pyplot as plt
import joblib
from pathlib import Path
import os
import glob
import numpy as np
        
class MLPstftModel:
    def __init__(self, hidden_layer_sizes=(100,), activation='relu', solver='adam', max_iter=200, alpha=0.001):
        self.model = MLPRegressor(hidden_layer_sizes=hidden_layer_sizes, activation=activation, solver=solver, max_iter=max_iter, alpha=alpha, random_state=42)

    def fit(self, X, y):
        self.model.fit(X, y)

    def predict(self, X, LPF = False, fs = 500.0, fc = 2.0, order = 4):
        y_pred = self.model.predict(X)

        # Filter the prediction
        if LPF:
            cutoff_freq = fc
            fs = 500  # Sampling frequency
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


def objects_list(directory):
    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    objects = []
    
    for file in csv_files:
        obj = WristOscillationsData_stft(file, fs=500, fc=100.0, LPF=False, f_min = 0.0, f_max = 5.0, f_res = 1.0)
        objects.append(obj)

    return objects


def concatenate_objects(objects):
    if not objects:
        return None, None

    X, y = [], []

    for obj in objects:
        X.append(obj.X)
        y.append(obj.y)

        
    X_all = np.vstack(X)
    y_all = np.vstack(y)
    return X_all, y_all

def RMSE(x, y):
    return np.sqrt(np.mean((y - x)**2))

if __name__ == "__main__":
    retrain, overwrite = False, False
    output_type = "angle"
    # Directory of train/test data
    dataset_name = "AbdullahSTFT"
    csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / dataset_name )

    # Loading data
    ## Specify directory of train and test data
    train_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / dataset_name / "Train" )
    test_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / dataset_name / "Test" )
    ## Import each dataset into a data object in a full list 
    Train_list = objects_list(train_directory)
    Test_list = objects_list(test_directory)
    ## Extract X, y and t from the data objects, concatenated in one
    X_train, y_train = concatenate_objects(Train_list)    
    X_test, y_test = concatenate_objects(Test_list)
    print(f"Shape of X_train | Y_train = {X_train.shape} | {y_train.shape}")
    print(f"Shape of X_test | Y_test = {X_test.shape} | {y_test.shape}")

    # Learning model: Multi-layer Perceptron (MLP) NN Regression
    ## Models path
    model_filename = str(Path(__file__).resolve().parents[2] / "Models" / ("MLP_stft" + output_type + ".joblib"))
    ## Retrain/overwrite
    if not retrain:
        MLP = joblib.load(model_filename)
    else:
        N = 256
        MLP = MLPstftModel(hidden_layer_sizes=(N,N), activation='relu', solver='adam', max_iter=1000, alpha=1e-3)
        MLP.fit(X_train, y_train)
        if overwrite:
            joblib.dump(MLP, model_filename)
    
    ## Predict using the learned model
    y_pred_train = MLP.predict(X_train)
    y_pred_test = MLP.predict(X_test)

    
    y_prediction_train = Train_list[0].recompose_array_from_stft(y_pred_train)
    y_ref_train = Train_list[0].recompose_array_from_stft(y_train)
    y_prediction_test = Test_list[0].recompose_array_from_stft(y_pred_test)   
    y_ref_test = Test_list[0].recompose_array_from_stft(y_test)

    # Evaluate the model
    r2adj_train = MLP.evaluate_R2adj(X = X_train, y = y_ref_train, y_pred = y_prediction_train)
    RMSE_train = RMSE(y_prediction_train, y_ref_train)
    r2adj_test = MLP.evaluate_R2adj(X = X_test, y = y_ref_test, y_pred = y_prediction_test)
    RMSE_test = RMSE(y_prediction_test, y_ref_test)
    print(f"Training Data | Adjusted R² = {r2adj_train:.4f} | RMSE = {RMSE_train}")
    print(f"Testing Data | Adjusted R² = {r2adj_test:.4f} | RMSE = {RMSE_test}")
    
    cutoff_freq = 2.0
    order = 6
    fs = 500
    nyquist = 0.5 * fs
    normal_cutoff = cutoff_freq / nyquist
    b, a = butter(order, normal_cutoff, btype='low', analog=False)

    y_filt_train = filtfilt(b,a, y_prediction_train)
    y_filt_test = filtfilt(b,a, y_prediction_test)

    r2adj_train_filt = MLP.evaluate_R2adj(X = X_train, y = y_ref_train, y_pred = y_filt_train)
    RMSE_train_filt= RMSE(y_filt_train, y_ref_train)
    r2adj_test_filt = MLP.evaluate_R2adj(X = X_test, y = y_ref_test, y_pred = y_filt_test)
    RMSE_test_filt = RMSE(y_filt_test, y_ref_test)
    print(f"Training Data | Adjusted R² = {r2adj_train_filt:.4f} | RMSE = {RMSE_train_filt}")
    print(f"Testing Data | Adjusted R² = {r2adj_test_filt:.4f} | RMSE = {RMSE_test_filt}")

    # Visualisation: plot the actual and predicted measurements from training and testing data
    Figures_directions = "Figures"
    figure_name = f"MLP_{output_type}_Predictions"
    fig, axs = plt.subplots(2, 2, figsize=(12, 5))
    axs[0, 0].plot(y_ref_train, label="Actual values", color='red', linestyle='dashed')
    axs[0, 0].plot(y_prediction_train, label="Predicted values", color='blue')
    axs[0, 0].set_title(f"MLP {output_type} Predictions - Train Data: R2adj = {r2adj_train:.4f}")
    axs[0, 0].set_xlabel("Time (s)")
    axs[0, 0].set_ylabel(output_type)
    axs[0, 0].legend()
    axs[0, 0].grid()
    axs[0, 1].plot(y_ref_test, label="Actual values", color='red', linestyle='dashed')
    axs[0, 1].plot(y_prediction_test, label="Predicted values", color='blue') 
    axs[0, 1].set_title(f"MLP {output_type} Predictions - Test Data: R2adj = {r2adj_test:.4f}")
    axs[0, 1].set_xlabel("Time (s)")
    axs[0, 1].set_ylabel(output_type)
    axs[0, 1].legend()
    axs[0, 1].grid()
    axs[1, 0].plot(y_ref_train, label="Actual values", color='red', linestyle='dashed')
    axs[1, 0].plot(y_filt_train, label="Predicted values", color='blue', )
    axs[1, 0].set_title(f"MLP {output_type} Filtered Predictions - Train Data: R2adj = {r2adj_train_filt:.4f}")
    axs[1, 0].set_xlabel("Time (s)")
    axs[1, 0].set_ylabel(output_type)
    axs[1, 0].legend()
    axs[1, 0].grid()
    axs[1, 1].plot(y_ref_test, label="Actual values", color='red', linestyle='dashed')
    axs[1, 1].plot(y_filt_test, label="Predicted values", color='blue')
    axs[1, 1].set_title(f"MLP {output_type} Filtered Predictions - Test Data: R2adj = {r2adj_test_filt:.4f}")
    axs[1, 1].set_xlabel("Time (s)")
    axs[1, 1].set_ylabel(output_type)
    axs[1, 1].legend()
    axs[1, 1].grid()
    plt.tight_layout()
    plt.savefig(f"Figures/{figure_name}.svg", dpi = 200)
    plt.show()