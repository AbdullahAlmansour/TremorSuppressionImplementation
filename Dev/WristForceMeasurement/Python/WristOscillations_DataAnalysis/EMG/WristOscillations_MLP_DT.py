from Python.WristOscillations_DataAnalysis.EMG.WristOscillationsData import WristOscillationsData
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
from scipy.signal import butter, filtfilt
from sklearn.metrics import roc_curve, auc, accuracy_score, classification_report
from pathlib import Path

import matplotlib.pyplot as plt
import joblib

import os
import glob
import pandas as pd
import numpy as np
from Python.WristOscillations_DataAnalysis.EMG.WristOscillationsData import WristOscillationsData
from sklearn.ensemble import RandomForestClassifier



        
class MLPModel:
    def __init__(self, hidden_layer_sizes=(100,), activation='relu', solver='adam', max_iter=200, alpha=0.001):
        self.model = MLPRegressor(hidden_layer_sizes=hidden_layer_sizes, activation=activation, solver=solver, max_iter=max_iter, alpha=alpha, random_state=42)

    def fit(self, X, y):
        self.model.fit(X, y)

    def predict(self, X, LPF = False, fs = 500.0, fc = 2.0, order = 6):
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



class DTModel:
    def __init__(self, n_estimators=10):
        self.model = RandomForestClassifier(n_estimators=n_estimators)

    def fit(self, X, y):
        self.model.fit(X, y)

    def predict(self, X, LPF=False, fs=500.0, fc=2.0, order=6):
        y_pred = self.model.predict(X)

        # Filter the prediction to smooth out high-frequency misclassifications (jitter)
        if LPF:
            cutoff_freq = fc
            nyquist = 0.5 * fs
            normal_cutoff = cutoff_freq / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            
            # The filter will output continuous fractions. We must snap it back to +1 or -1.
            y_smoothed = filtfilt(b, a, y_pred)
            y_pred = np.where(y_smoothed >= 0, 1, -1)

        return y_pred

    def evaluate_classification(self, y_true, y_pred):
        accuracy = accuracy_score(y_true, y_pred)
        report = classification_report(y_true, y_pred)
        return accuracy, report
    
    def plot_roc(self, X, y):
        # predict_proba returns probabilities for classes. Index 1 targets the positive class.
        y_score = self.model.predict_proba(X)[:, 1]

        fpr, tpr, thresholds = roc_curve(y, y_score)
        roc_auc = auc(fpr, tpr)

        plt.figure()
        plt.plot(fpr, tpr, label=f"AUC = {roc_auc:.3f}")
        plt.plot([0, 1], [0, 1], "k--")
        plt.xlabel("False Positive Rate")
        plt.ylabel("True Positive Rate")
        plt.title("ROC Curve")
        plt.legend()
        plt.grid()
        plt.show()

        return roc_auc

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
    output_type = "phasic_angle"
    retrain, overwrite = True, False
    LPF = False 
    fc = 2.0
    order = 1
    
    # Directory of train/test data
    dataset_name = "EMG_Dataset3"
    csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / dataset_name )

    # Loading data
    ## Specify directory of train and test data
    train_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / dataset_name / "Train" )
    test_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / dataset_name / "Test" )
    ## Import each dataset into a data object in a full list 
    Train_list = objects_list(train_directory, output_type=output_type)
    Test_list = objects_list(test_directory, output_type=output_type)
    ## Extract X, y and t from the data objects, concatenated in one
    X_train, y_train, t_train = concatenate_objects(Train_list)    
    X_test, y_test, t_test = concatenate_objects(Test_list)

    # Learning model: Multi-layer Perceptron (MLP) NN Regression
    ## Models path
    model_filename = str(Path(__file__).resolve().parents[2] / "Models" / ("MLP_" + output_type + ".joblib"))
    ## Retrain/overwrite
    if not retrain:
        MLP = joblib.load(model_filename)
    else:
        N = 8
        MLP = MLPModel(hidden_layer_sizes=(N,N), activation='relu', solver='lbfgs', max_iter=5000, alpha=1e-3)
        MLP.fit(X_train, y_train)
        if overwrite:
            joblib.dump(MLP, model_filename)
    
    ## Predict using the learned model
    y_pred_train = MLP.predict(X_train, LPF=LPF, fc=fc, order=order)
    y_pred_test = MLP.predict(X_test, LPF=LPF, fc=fc, order=order)

    # Max on a moving window for y_pred_train and y_pred_test
    def max_moving_window(data, window_size):
        return np.array([np.max(data[max(0, i - window_size + 1):i + 1]) for i in range(len(data))])
    
    # Min on moving window for y_pred_train and y_pred_test
    def min_moving_window(data, window_size):
        return np.array([np.min(data[max(0, i - window_size + 1):i + 1]) for i in range(len(data))])
    
    # Avrg on moving window for y_pred_train and y_pred_test
    def avg_moving_window(data, window_size):
        return np.array([np.mean(data[max(0, i - window_size + 1):i + 1]) for i in range(len(data))])
    
    y_pred_train_max = max_moving_window(y_pred_train, window_size=10)
    y_pred_test_max = max_moving_window(y_pred_test, window_size=10)
    y_pred_train_min = min_moving_window(y_pred_train, window_size=10)
    y_pred_test_min = min_moving_window(y_pred_test, window_size=10)
    y_pred_train_avg = avg_moving_window(y_pred_train, window_size=10)

    # Train DT based on MLP predictions and X
    X_train_DT = X_train
    X_train_DT = np.hstack((X_train_DT, y_pred_train.reshape(-1, 1)))

    DT = DTModel(n_estimators=100)
    DT.fit(X_train_DT, y_train)

    # Predict using the learned DT model
    X_test_DT = X_test
    X_test_DT = np.hstack((X_test_DT, y_pred_test.reshape(-1, 1)))
    y_pred_DT_test = DT.predict(X_test_DT, LPF=LPF, fc=fc, order=order) 



    # ROC Curve for DT model
    roc_auc = DT.plot_roc(X_test_DT, y_test)


    plt.figure(figsize=(12, 6))
    plt.subplot(2, 1, 1)
    plt.plot(t_test, y_test, label='True', color='blue')
    plt.plot(t_test, y_pred_test, label='MLP Prediction', color='orange')
    plt.plot(t_test, y_pred_DT_test, label='DT Prediction', color='green')
    plt.title('MLP and DT Predictions vs True Values')
    plt.xlabel('Time (s)')
    plt.ylabel('Phasic Angle')
    plt.legend()

    plt.subplot(2, 1, 2)
    plt.plot(t_test, y_test, label='True', color='blue')
    plt.plot(t_test, y_pred_DT_test, label='DT Prediction', color='green')
    plt.title('DT Predictions vs True Values')
    plt.xlabel('Time (s)')
    plt.ylabel('Phasic Angle')
    plt.legend()

    plt.tight_layout()
    plt.show()
