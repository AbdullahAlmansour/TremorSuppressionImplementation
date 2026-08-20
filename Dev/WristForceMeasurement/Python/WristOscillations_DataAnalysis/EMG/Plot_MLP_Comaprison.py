import matplotlib.pyplot as plt
import numpy as np

def plot_rmse_ablation():
    channels = [f"Ch {i}" for i in range(8)]
    rmse = [0.2322, 0.2120, 0.2326, 0.2116, 0.2142, 0.2166, 0.2301, 0.2209]

    plt.figure(figsize=(10, 6))
    
    # Plot bars with a distinct color to highlight error
    bars = plt.bar(channels, rmse, color='#d62728', alpha=0.8, edgecolor='black')
    
    # Aesthetics
    plt.title('Impact of Channel Exclusion on Estimation Error (RMSE)', fontsize=14, pad=15)
    plt.xlabel('Excluded Channel', fontsize=12)
    plt.ylabel('RMSE (Degrees)', fontsize=12)
    
    # Set y-axis to start near the minimum error to exaggerate differences
    plt.ylim([0.20, 0.24])
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Add numerical labels on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.0005, f'{yval:.4f}', ha='center', va='bottom', fontsize=10)

    plt.tight_layout()
    plt.show()

plot_rmse_ablation()

