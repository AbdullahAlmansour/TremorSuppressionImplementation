from WristOscillationsDataMMG import WristOscillationsDataMMG
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
from scipy.signal import butter, filtfilt
from pathlib import Path
import matplotlib.pyplot as plt
import joblib
from pathlib import Path
import os
import glob
import pandas as pd
import numpy as np
        
def objects_list(directory, output_type):

    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    objects = [] 
    
    for file in csv_files:
        obj = WristOscillationsDataMMG(
            file,
            output_type=output_type,
            rolling_window=1.0,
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

if __name__ == "__main__":
    output_type = "angle"
    retrain, overwrite = False, False
    LPF = True 
    fc = 5.0
    order = 1
    
    # Directory of train/test data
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

    # Plot the first 10 seconds of the training samples, and the first 16 features (MMG channels) for visualisation
    plt.figure(figsize=(12, 6))
    for i in range(16):
        plt.subplot(4, 4, i + 1)
        plt.plot(t_train[:int(20 * 187.5)], X_train[:int(20 * 187.5), i], label=f"MMG Ch {i + 1}")
        plt.title(f"MMG Ch {i + 1}")
        plt.xlabel("Time (s)")
        plt.ylabel("Standardised Amplitude")
        plt.grid()

    plt.tight_layout()

    plt.figure(figsize=(12, 6))
    plt.plot(t_train[:int(20 * 187.5)], y_train[:int(20 * 187.5)], label="Angle", color='green')
    plt.title("Angle over Time (First 10 seconds of Training Data)")
    plt.xlabel("Time (s)")
    plt.ylabel("Angle (Normalised)")
    plt.legend()
    plt.grid()
    plt.show()
