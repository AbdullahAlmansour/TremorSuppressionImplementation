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
        3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
        # Four Layers
        4, 4, 4, 4, 4, 4, 4, 4, 4, 4,
        # Five Layers
        5, 5, 5, 5, 5, 5, 5, 5, 5, 5
    ],
    "Neurons": [
        # One Layer
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64,
        # Two Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64,
        # Three Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64,
        # Four Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64,
        # Five Layers
        2, 4, 6, 8, 10, 12, 14, 16, 32, 64
    ],
    "Train_RMSE": [
        # One Layer
        0.2491, 0.2141, 0.1909, 0.1827, 0.1665, 0.1571, 0.1400, 0.1392, 0.0964, 0.0586,
        # Two Layers
        0.2278, 0.2028, 0.1697, 0.1550, 0.1489, 0.1284, 0.1171, 0.1117, 0.0660, 0.0412,
        # Three Layers
        0.2273, 0.1970, 0.1689, 0.1529, 0.1351, 0.1205, 0.1083, 0.0946, 0.0504, 0.0342,
        # Four Layers
        0.2281, 0.1997, 0.1745, 0.1437, 0.1312, 0.1125, 0.0988, 0.0908, 0.0482, 0.0292,
        # Five Layers
        0.6071, 0.1996, 0.1677, 0.1480, 0.1271, 0.1142, 0.0944, 0.0891, 0.0389, 0.0320
    ],
    "Test_RMSE": [
        # One Layer
        0.2816, 0.2653, 0.2949, 0.3330, 0.3525, 0.3567, 0.3979, 0.3765, 0.4402, 0.4536,
        # Two Layers
        0.2341, 0.2801, 0.3033, 0.2873, 0.3112, 0.2890, 0.3086, 0.3086, 0.3496, 0.3174,
        # Three Layers
        0.2363, 0.2406, 0.2986, 0.2929, 0.3175, 0.3233, 0.3165, 0.2788, 0.3057, 0.2744,
        # Four Layers
        0.2624, 0.2704, 0.2611, 0.3367, 0.3245, 0.3020, 0.3209, 0.3341, 0.3130, 0.2740,
        # Five Layers
        0.5399, 0.2583, 0.2573, 0.3023, 0.3004, 0.3261, 0.3149, 0.3141, 0.2849, 0.2740
    ]
}

# 2. Convert to DataFrame
df = pd.DataFrame(data)

# 3. Pivot dataframes to construct 2D matrices for the heatmaps
neuron_order = [2, 4, 6, 8, 10, 12, 14, 16, 32, 64]
matrix_train_rmse = df.pivot(index="Neurons", columns="Layers", values="Train_RMSE").reindex(neuron_order)
matrix_test_rmse = df.pivot(index="Neurons", columns="Layers", values="Test_RMSE").reindex(neuron_order)

# 4. Generate the side-by-side plot layout for RMSE comparison
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# Subplot 1: Training RMSE Heatmap
sns.heatmap(matrix_train_rmse, annot=True, fmt=".4f", cmap="rocket_r", ax=ax1, 
            cbar_kws={'label': 'RMSE'})
ax1.set_title("Training Data: Root Mean Squared Error (RMSE)")
ax1.set_xlabel("Number of Hidden Layers")
ax1.set_ylabel("Neurons per Layer")
ax1.invert_yaxis()  # Keeps lower neuron counts at the bottom

# Subplot 2: Testing RMSE Heatmap
sns.heatmap(matrix_test_rmse, annot=True, fmt=".4f", cmap="rocket_r", ax=ax2, 
            cbar_kws={'label': 'RMSE'})
ax2.set_title("Testing Data: Root Mean Squared Error (RMSE)")
ax2.set_xlabel("Number of Hidden Layers")
ax2.set_ylabel("Neurons per Layer")
ax2.invert_yaxis()

plt.tight_layout()
plt.show()

# DATA

# create a heat map with these values: Evaluating configurations for 1 Hidden Layer(s):
#   Neurons:   2 per layer | Train R²_adj: 0.8316, RMSE: 0.2491 | Test R²_adj: 0.7270, RMSE: 0.2816
#   Neurons:   4 per layer | Train R²_adj: 0.8756, RMSE: 0.2141 | Test R²_adj: 0.7577, RMSE: 0.2653
#   Neurons:   6 per layer | Train R²_adj: 0.9011, RMSE: 0.1909 | Test R²_adj: 0.7006, RMSE: 0.2949
#   Neurons:   8 per layer | Train R²_adj: 0.9095, RMSE: 0.1827 | Test R²_adj: 0.6181, RMSE: 0.3330
#   Neurons:  10 per layer | Train R²_adj: 0.9248, RMSE: 0.1665 | Test R²_adj: 0.5722, RMSE: 0.3525
#   Neurons:  12 per layer | Train R²_adj: 0.9330, RMSE: 0.1571 | Test R²_adj: 0.5620, RMSE: 0.3567
#   Neurons:  14 per layer | Train R²_adj: 0.9468, RMSE: 0.1400 | Test R²_adj: 0.4547, RMSE: 0.3979
#   Neurons:  16 per layer | Train R²_adj: 0.9474, RMSE: 0.1392 | Test R²_adj: 0.5118, RMSE: 0.3765
#   Neurons:  32 per layer | Train R²_adj: 0.9748, RMSE: 0.0964 | Test R²_adj: 0.3328, RMSE: 0.4402
#   Neurons:  64 per layer | Train R²_adj: 0.9907, RMSE: 0.0586 | Test R²_adj: 0.2914, RMSE: 0.4536

# Evaluating configurations for 2 Hidden Layer(s):
#   Neurons:   2 per layer | Train R²_adj: 0.8592, RMSE: 0.2278 | Test R²_adj: 0.8113, RMSE: 0.2341
#   Neurons:   4 per layer | Train R²_adj: 0.8884, RMSE: 0.2028 | Test R²_adj: 0.7299, RMSE: 0.2801
#   Neurons:   6 per layer | Train R²_adj: 0.9218, RMSE: 0.1697 | Test R²_adj: 0.6831, RMSE: 0.3033
#   Neurons:   8 per layer | Train R²_adj: 0.9348, RMSE: 0.1550 | Test R²_adj: 0.7157, RMSE: 0.2873
#   Neurons:  10 per layer | Train R²_adj: 0.9399, RMSE: 0.1489 | Test R²_adj: 0.6664, RMSE: 0.3112
#   Neurons:  12 per layer | Train R²_adj: 0.9553, RMSE: 0.1284 | Test R²_adj: 0.7124, RMSE: 0.2890
#   Neurons:  14 per layer | Train R²_adj: 0.9628, RMSE: 0.1171 | Test R²_adj: 0.6720, RMSE: 0.3086
#   Neurons:  16 per layer | Train R²_adj: 0.9661, RMSE: 0.1117 | Test R²_adj: 0.6721, RMSE: 0.3086
#   Neurons:  32 per layer | Train R²_adj: 0.9882, RMSE: 0.0660 | Test R²_adj: 0.5791, RMSE: 0.3496
#   Neurons:  64 per layer | Train R²_adj: 0.9954, RMSE: 0.0412 | Test R²_adj: 0.6531, RMSE: 0.3174

# Evaluating configurations for 3 Hidden Layer(s):
#   Neurons:   2 per layer | Train R²_adj: 0.8598, RMSE: 0.2273 | Test R²_adj: 0.8077, RMSE: 0.2363
#   Neurons:   4 per layer | Train R²_adj: 0.8947, RMSE: 0.1970 | Test R²_adj: 0.8007, RMSE: 0.2406
#   Neurons:   6 per layer | Train R²_adj: 0.9226, RMSE: 0.1689 | Test R²_adj: 0.6931, RMSE: 0.2986
#   Neurons:   8 per layer | Train R²_adj: 0.9366, RMSE: 0.1529 | Test R²_adj: 0.7045, RMSE: 0.2929
#   Neurons:  10 per layer | Train R²_adj: 0.9505, RMSE: 0.1351 | Test R²_adj: 0.6530, RMSE: 0.3175
#   Neurons:  12 per layer | Train R²_adj: 0.9606, RMSE: 0.1205 | Test R²_adj: 0.6402, RMSE: 0.3233
#   Neurons:  14 per layer | Train R²_adj: 0.9682, RMSE: 0.1083 | Test R²_adj: 0.6551, RMSE: 0.3165
#   Neurons:  16 per layer | Train R²_adj: 0.9757, RMSE: 0.0946 | Test R²_adj: 0.7323, RMSE: 0.2788
#   Neurons:  32 per layer | Train R²_adj: 0.9931, RMSE: 0.0504 | Test R²_adj: 0.6781, RMSE: 0.3057
#   Neurons:  64 per layer | Train R²_adj: 0.9968, RMSE: 0.0342 | Test R²_adj: 0.7408, RMSE: 0.2744


# Evaluating configurations for 4 Hidden Layer(s):
#   Neurons:   2 per layer | Train R²_adj: 0.8588, RMSE: 0.2281 | Test R²_adj: 0.7628, RMSE: 0.2624
#   Neurons:   4 per layer | Train R²_adj: 0.8917, RMSE: 0.1997 | Test R²_adj: 0.7482, RMSE: 0.2704
#   Neurons:   6 per layer | Train R²_adj: 0.9174, RMSE: 0.1745 | Test R²_adj: 0.7652, RMSE: 0.2611
#   Neurons:   8 per layer | Train R²_adj: 0.9440, RMSE: 0.1437 | Test R²_adj: 0.6095, RMSE: 0.3367
#   Neurons:  10 per layer | Train R²_adj: 0.9533, RMSE: 0.1312 | Test R²_adj: 0.6375, RMSE: 0.3245
#   Neurons:  12 per layer | Train R²_adj: 0.9657, RMSE: 0.1125 | Test R²_adj: 0.6860, RMSE: 0.3020
#   Neurons:  14 per layer | Train R²_adj: 0.9735, RMSE: 0.0988 | Test R²_adj: 0.6455, RMSE: 0.3209
#   Neurons:  16 per layer | Train R²_adj: 0.9776, RMSE: 0.0908 | Test R²_adj: 0.6157, RMSE: 0.3341
#   Neurons:  32 per layer | Train R²_adj: 0.9937, RMSE: 0.0482 | Test R²_adj: 0.6627, RMSE: 0.3130
#   Neurons:  64 per layer | Train R²_adj: 0.9977, RMSE: 0.0292 | Test R²_adj: 0.7415, RMSE: 0.2740

# Evaluating configurations for 5 Hidden Layer(s):
#   Neurons:   2 per layer | Train R²_adj: -0.0003, RMSE: 0.6071 | Test R²_adj: -0.0037, RMSE: 0.5399
#   Neurons:   4 per layer | Train R²_adj: 0.8919, RMSE: 0.1996 | Test R²_adj: 0.7702, RMSE: 0.2583
#   Neurons:   6 per layer | Train R²_adj: 0.9237, RMSE: 0.1677 | Test R²_adj: 0.7719, RMSE: 0.2573
#   Neurons:   8 per layer | Train R²_adj: 0.9405, RMSE: 0.1480 | Test R²_adj: 0.6854, RMSE: 0.3023
#   Neurons:  10 per layer | Train R²_adj: 0.9562, RMSE: 0.1271 | Test R²_adj: 0.6893, RMSE: 0.3004
#   Neurons:  12 per layer | Train R²_adj: 0.9646, RMSE: 0.1142 | Test R²_adj: 0.6337, RMSE: 0.3261
#   Neurons:  14 per layer | Train R²_adj: 0.9758, RMSE: 0.0944 | Test R²_adj: 0.6586, RMSE: 0.3149
#   Neurons:  16 per layer | Train R²_adj: 0.9784, RMSE: 0.0891 | Test R²_adj: 0.6603, RMSE: 0.3141
#   Neurons:  32 per layer | Train R²_adj: 0.9959, RMSE: 0.0389 | Test R²_adj: 0.7205, RMSE: 0.2849
#   Neurons:  64 per layer | Train R²_adj: 0.9972, RMSE: 0.0320 | Test R²_adj: 0.7415, RMSE: 0.2740

