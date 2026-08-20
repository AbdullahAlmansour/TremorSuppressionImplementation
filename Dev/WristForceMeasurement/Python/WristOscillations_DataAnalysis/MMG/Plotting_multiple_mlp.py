import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Structure the raw data into a dictionary layout
data = {
    "Layers": [
        # One Layer
        1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
        # Two Layers
        2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
        # Three Layers
        3, 3, 3, 3, 3, 3, 3, 3, 3, 3
    ],
    "Neurons": [
        # One Layer
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64,
        # Two Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64, 
        # Three Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64
    ],
    "Test_R2adj": [
        # One Layer
        0.7410, 0.8012, 0.7954, 0.8036, 0.8293, 0.8274, 0.8115, 0.8045, 0.7658, 0.7638,
        # Two Layers
        0.7756, 0.8123, 0.8398, 0.8069, 0.8455, 0.8124, 0.7774, 0.8217, 0.8116, 0.7631,
        # Three Layers
        0.7869, 0.8324, 0.8156, 0.8343, 0.8229, 0.8456, 0.7944, 0.8328, 0.8203, 0.8161
    ],
    "Test_RMSE": [
        # One Layer
        0.2757, 0.2415, 0.2450, 0.2401, 0.2238, 0.2250, 0.2352, 0.2395, 0.2621, 0.2632,
        # Two Layers
        0.2566, 0.2347, 0.2168, 0.2380, 0.2129, 0.2346, 0.2556, 0.2287, 0.2351, 0.2636,
        # Three Layers
        0.2500, 0.2218, 0.2326, 0.2204, 0.2280, 0.2129, 0.2456, 0.2215, 0.2296, 0.2323
    ]
}

# 2. Convert to DataFrame
df = pd.DataFrame(data)

# 3. Pivot dataframes to construct 2D matrices for the heatmaps
# Reindexing rows ensures the Y-axis counts up from 2 to 128
neuron_order = [2, 4, 6, 8, 10, 12, 14, 16, 32, 64, 128]
matrix_r2 = df.pivot(index="Neurons", columns="Layers", values="Test_R2adj").reindex(neuron_order)
matrix_rmse = df.pivot(index="Neurons", columns="Layers", values="Test_RMSE").reindex(neuron_order)

# 4. Generate the side-by-side plot layout
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Subplot 1: Adjusted R² Heatmap (Higher is better -> 'viridis' or 'Blues')
sns.heatmap(matrix_r2, annot=True, fmt=".4f", cmap="viridis", ax=ax1, 
            cbar_kws={'label': 'Adjusted $R^2$'})
ax1.set_title("Testing Data: Adjusted $R^2$ Heatmap")
ax1.set_xlabel("Number of Hidden Layers")
ax1.set_ylabel("Neurons per Layer")
ax1.invert_yaxis()  # Keeps lower neuron counts at the bottom

# Subplot 2: RMSE Heatmap (Lower is better -> 'rocket_r' or 'Reds_r' inverted)
sns.heatmap(matrix_rmse, annot=True, fmt=".4f", cmap="rocket_r", ax=ax2, 
            cbar_kws={'label': 'RMSE'})
ax2.set_title("Testing Data: RMSE Heatmap")
ax2.set_xlabel("Number of Hidden Layers")
ax2.set_ylabel("Neurons per Layer")
ax2.invert_yaxis()

plt.tight_layout()
plt.show()

# Plot the RMSE only
plt.figure(figsize=(8, 6))
sns.heatmap(matrix_rmse, annot=True, fmt=".4f", cmap="rocket_r", cbar_kws={'label': 'RMSE'})
plt.title("Testing Data: RMSE Heatmap")
plt.xlabel("Number of Hidden Layers")
plt.ylabel("Neurons per Layer")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.show()


import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Structure the raw data into a dictionary layout
data = {
    "Layers": [
        # One Layer
        1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
        # Two Layers
        2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 
        # Three Layers
        3, 3, 3, 3, 3, 3, 3, 3, 3, 3
    ],
    "Neurons": [
        # One Layer
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64, 
        # Two Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64,
        # Three Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64
    ],
    "Train_R2adj": [
        # One Layer
        0.8501, 0.8891, 0.9060, 0.9162, 0.9282, 0.9379, 0.9368, 0.9434, 0.9599, 0.9753,
        # Two Layers
        0.8697, 0.9054, 0.9292, 0.9377, 0.9454, 0.9489, 0.9575, 0.9610, 0.9801, 0.9902,
        # Three Layers
        0.8697, 0.9031, 0.9274, 0.9440, 0.9500, 0.9568, 0.9618, 0.9623, 0.9847, 0.9948
    ],
    "Train_RMSE": [
        # One Layer
        0.2344, 0.2016, 0.1856, 0.1753, 0.1622, 0.1509, 0.1521, 0.1440, 0.1212, 0.0952,
        # Two Layers
        0.2185, 0.1862, 0.1611, 0.1511, 0.1415, 0.1368, 0.1248, 0.1196, 0.0854, 0.0599,
        # Three Layers
        0.2185, 0.1885, 0.1631, 0.1433, 0.1354, 0.1258, 0.1183, 0.1175, 0.0749, 0.0438
    ]
}

# 2. Convert to DataFrame
df = pd.DataFrame(data)

# 3. Pivot dataframes to construct 2D matrices for the heatmaps
neuron_order = [2, 4, 6, 8, 10, 12, 14, 16, 32, 64, 128]
matrix_train_r2 = df.pivot(index="Neurons", columns="Layers", values="Train_R2adj").reindex(neuron_order)
matrix_train_rmse = df.pivot(index="Neurons", columns="Layers", values="Train_RMSE").reindex(neuron_order)

# 4. Generate the side-by-side plot layout
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Subplot 1: Training Adjusted R² Heatmap
sns.heatmap(matrix_train_r2, annot=True, fmt=".4f", cmap="mako", ax=ax1, 
            cbar_kws={'label': 'Adjusted $R^2$'})
ax1.set_title("Training Data: Adjusted $R^2$ Heatmap")
ax1.set_xlabel("Number of Hidden Layers")
ax1.set_ylabel("Neurons per Layer")
ax1.invert_yaxis()  # Keeps lower neuron counts at the bottom

# Subplot 2: Training RMSE Heatmap
sns.heatmap(matrix_train_rmse, annot=True, fmt=".4f", cmap="rocket_r", ax=ax2, 
            cbar_kws={'label': 'RMSE'})
ax2.set_title("Training Data: RMSE Heatmap")
ax2.set_xlabel("Number of Hidden Layers")
ax2.set_ylabel("Neurons per Layer")
ax2.invert_yaxis()

plt.tight_layout()
plt.show()