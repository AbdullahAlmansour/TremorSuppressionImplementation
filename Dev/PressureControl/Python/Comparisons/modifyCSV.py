import numpy as np
import matplotlib.pyplot as plt
import csv

P_step_csv = 'ControlComparison/DynamicTests/P_set1/stepInput_PControl.csv'
P_sinusoidal_csv = 'ControlComparison/DynamicTests/P_set1/sinusoidalInput_PControl.csv'
P_triangular_csv = 'ControlComparison/DynamicTests/P_set1/triangularInput_PControl.csv'
P_chirp_csv = 'ControlComparison/DynamicTests/P_set1/chirpInput_PControl.csv'

# Open each CSV file, and modify the fourth column (uc) by dividing it by 800
def modify_csv(file_path):
    with open(file_path, 'r') as csvfile:
        reader = csv.reader(csvfile)
        rows = list(reader)

    for row in rows[1:]:  # Skip header
        row[3] = str(float(row[3]) / 800)  # Modify uc column

    with open(file_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerows(rows)
        print(f"Modified {file_path} successfully.")

modify_csv(P_step_csv)
modify_csv(P_sinusoidal_csv)
modify_csv(P_triangular_csv)
modify_csv(P_chirp_csv)
print("All specified CSV files have been modified.")