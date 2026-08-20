import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

output_type = "angle"  # Change to "force" if needed

results_csv_path = str(Path(__file__).resolve().parents[3] / "Results" / ("MLP_MMG_" + output_type + "_results.csv"))

# Read the CSV file and extract the relevant columns
data = np.genfromtxt(results_csv_path, delimiter=',', skip_header=1)
neuron_counts = data[:, 0].astype(int)
r2adj_values = data[:, 1]

t_test = data[:, 2]
y_test = data[:, 3]
y_pred_test = data[:, 4]

# Plot y_test and y_pred_test against t_test
plt.figure(figsize=(12, 6))
plt.subplot(2, 1, 1)
plt.plot(t_test, y_test, label="True", color='blue')
plt.plot(t_test, y_pred_test, label="Predicted", color='orange', alpha=0.7)
plt.title("Testing Data: True vs Predicted")
plt.xlabel("Time (s)")
plt.ylabel("Angle (degrees)")
plt.legend()
plt.grid()  

plt.subplot(2, 1, 2)
plt.plot(neuron_counts, r2adj_values, marker='o', linestyle='-', color='green')
plt.title("Adjusted R² vs. Hidden Layer Neurons")
plt.xlabel("Number of Neurons")
plt.ylabel("Adjusted R²")
plt.grid()
plt.tight_layout()
plt.show()

