import csv
import os
import matplotlib.pyplot as plt
import numpy as np

files = ['Data/Loadcell/loadcell_data_0.csv',
            'Data/Loadcell/loadcell_data_1.csv',
            'Data/Loadcell/loadcell_data_2.csv']

def load_calibration_data(file_path):
    readings = []
    with open(file_path, mode='r') as file:
        reader = csv.reader(file)
        # next(reader)  # Skip header if present
        for row in reader:
            if len(row) >= 0:
                readings.append(float(row[0]))
    return readings


# Load calibration data
Weights = [0, 10, 20, 50, 100, 200, 500]  # in grams
Measurements = []
for file in files:
    Measurements = load_calibration_data(file)
    np_Weights = np.array(Weights)
    np_Measurements = np.array(Measurements)
    np_Measurements = np_Measurements - np_Measurements[0]  # Zero the measurements based

    # Fit a polynomial (e.g., 2nd degree) to the calibration data
    degree = 1
    coefficients = np.polyfit(np_Measurements, np_Weights, degree)
    polynomial = np.poly1d(coefficients)    

    # Generate fitted values for plotting
    fitted_Weights = polynomial(np_Measurements)
    print(np_Measurements)
    print(f"Fitted coefficients for {file}: {coefficients}")

    # Plot original data and fitted curve
    plt.scatter(np_Measurements, np_Weights, color='blue', label='Calibration Data')
    plt.plot(np_Measurements, fitted_Weights, color='red', label='Fitted Curve')
    plt.xlabel('Load Cell Measurement')
    plt.ylabel('Weight (grams)')
    plt.title('Load Cell Calibration Fitting')
    plt.legend()
    plt.grid()
    plt.show()