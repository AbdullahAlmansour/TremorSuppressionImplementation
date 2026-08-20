import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# --- 1. Data Extraction ---
y_labels = [2, 4, 8, 16, 32, 64]
x_labels = [1, 2, 3]

# Train RMSE
train_rmse = np.array([
    [0.2349, 0.2733, 0.4916],
    [0.2112, 0.1955, 0.1967],
    [0.1921, 0.1767, 0.1733],
    [0.1757, 0.1536, 0.1410],
    [0.1605, 0.1163, 0.0973],
    [0.1355, 0.0815, 0.0521]
])

# Test RMSE
test_rmse = np.array([
    [0.2523, 0.2805, 0.4978],
    [0.2281, 0.2104, 0.2276],
    [0.2236, 0.2113, 0.2207],
    [0.2290, 0.2277, 0.2397],
    [0.2378, 0.2703, 0.2829],
    [0.2433, 0.3034, 0.2742]
])

# --- 2. Visualisation Functions ---

def plot_heatmap_pair(train_data, test_data, title_train, title_test, main_title, cmap_train, cmap_test):
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    
    # Removed the y=1.02 offset
    fig.suptitle(main_title, fontsize=16, weight='bold')
    
    # Plot Train Data
    sns.heatmap(train_data, annot=True, fmt=".4f", cmap=cmap_train, 
                xticklabels=x_labels, yticklabels=y_labels, ax=axes[0], 
                cbar_kws={'label': 'RMSE'}, linewidths=.5)
    axes[0].set_title(title_train, fontsize=14)
    axes[0].set_xlabel("Number of Hidden Layers", fontsize=12)
    axes[0].set_ylabel("Number of Neurons per Layer (N)", fontsize=12)
    axes[0].invert_yaxis()  
    
    # Plot Test Data
    sns.heatmap(test_data, annot=True, fmt=".4f", cmap=cmap_test, 
                xticklabels=x_labels, yticklabels=y_labels, ax=axes[1], 
                cbar_kws={'label': 'RMSE'}, linewidths=.5)
    axes[1].set_title(title_test, fontsize=14)
    axes[1].set_xlabel("Number of Hidden Layers", fontsize=12)
    axes[1].set_ylabel("Number of Neurons per Layer (N)", fontsize=12)
    axes[1].invert_yaxis()  
    
    # The 'rect' parameter tells tight_layout to leave the top 5% of the figure empty for the title
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.show()

# --- 3. Generate the Plots ---

# RMSE Plot 
plot_heatmap_pair(
    train_data=train_rmse, 
    test_data=test_rmse, 
    title_train="Training Data: Root Mean Square Error (RMSE)", 
    title_test="Testing Data: Root Mean Square Error (RMSE)",
    main_title="MLP Hyperparameter Tuning using (RMSE) for EMG-based Force Estimation",
    cmap_train="Reds_r", 
    cmap_test="Reds_r"
)