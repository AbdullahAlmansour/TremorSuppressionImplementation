from Python.WristOscillations_DataAnalysis.EMG.WristOscillationsData import WristOscillationsData
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_curve, auc, accuracy_score, classification_report
from scipy.signal import butter, filtfilt
from pathlib import Path
import matplotlib.pyplot as plt
import joblib
import os
import glob
import pandas as pd
import numpy as np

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


if __name__ == "__main__":
    output_type = "phasic_angle"
    retrain, overwrite = True, False
    LPF = False 
    fc = 2.0
    order = 6
    
    # Directory of train/test data
    dataset_name = "EMG_Dataset2"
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

    # Learning model: Random Forest Classifier
    ## Models path
    models_dir = Path(__file__).resolve().parents[2] / "Models"
    os.makedirs(models_dir, exist_ok=True)  # Added to ensure directory exists before saving
    model_filename = str(models_dir / f"DT_{output_type}.joblib")
    
    ## Retrain/overwrite
    if not retrain and os.path.exists(model_filename):
        DT = joblib.load(model_filename)
    else:
        DT = DTModel(n_estimators=100)
        DT.fit(X_train, y_train)
        if overwrite:
            joblib.dump(DT, model_filename)
    
    # Predict using the learned model
    y_pred_train = DT.predict(X_train, LPF=LPF, fc=fc, order=order)
    y_pred_test = DT.predict(X_test, LPF=LPF, fc=fc, order=order)

    # Plot ROC using testing data
    DT.plot_roc(X=X_test, y=y_test)

    ## Evaluate the model
    acc_train, report_train = DT.evaluate_classification(y_train, y_pred_train)
    acc_test, report_test = DT.evaluate_classification(y_test, y_pred_test)
    
    print(f"--- Training Data Evaluation ---\nAccuracy = {acc_train:.4f}\n{report_train}")
    print(f"--- Testing Data Evaluation ---\nAccuracy = {acc_test:.4f}\n{report_test}")

    # Visualisation: plot the actual and predicted classes
    Figures_directions = "Figures"
    os.makedirs(Figures_directions, exist_ok=True) # Ensure directory exists
    figure_name = f"DT_{output_type}_Predictions"
    
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))
    
    # Train Data Plot
    axs[0].step(t_train, y_train, label="Actual values", color='blue', alpha=0.6)
    axs[0].step(t_train, y_pred_train, label="Predicted values", color='red', linestyle='--', alpha=0.8)
    axs[0].set_title(f"Train Data Predictions: Acc = {acc_train:.2%}")
    axs[0].set_xlabel("Time (s)")
    axs[0].set_ylabel("Class (+1 / -1)")
    axs[0].set_yticks([-1, 1])
    axs[0].legend()
    axs[0].grid(True, axis='y')
    
    # Test Data Plot
    axs[1].step(t_test, y_test, label="Actual values", color='blue', alpha=0.6)
    axs[1].step(t_test, y_pred_test, label="Predicted values", color='red', linestyle='--', alpha=0.8)
    axs[1].set_title(f"Test Data Predictions: Acc = {acc_test:.2%}")
    axs[1].set_xlabel("Time (s)")
    axs[1].set_ylabel("Class (+1 / -1)")
    axs[1].set_yticks([-1, 1])
    axs[1].legend()
    axs[1].grid(True, axis='y')
    
    plt.tight_layout()
    # plt.savefig(f"{Figures_directions}/{figure_name}.svg", dpi=200)
    plt.show()