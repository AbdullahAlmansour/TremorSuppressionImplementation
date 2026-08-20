import matplotlib.pyplot as plt
import numpy as np

def plot_leave_one_out_importance():
    # --- Data Definition ---
    # Baseline values from the complete 16-channel evaluation
    baseline_r2 = 0.8007
    baseline_rmse = 0.2406
    
    # 1-based indexing for the report (Channels 1 to 16)
    channels = np.arange(1, 17)
    
    # Performance when the corresponding channel is REMOVED
    # (Data corresponding to removing Ch 0, 1, 2... 15 mapped to 1-16)
    r2_adj = [0.5337, 0.6277, 0.5983, 0.6568, 0.5218, 0.6351, 0.6081, 0.6063, 
              0.4996, 0.5670, 0.5943, 0.6139, 0.6285, 0.6647, 0.6103, 0.5670]

    rmse = [0.3681, 0.3289, 0.3417, 0.3158, 0.3728, 0.3257, 0.3375, 0.3383, 
            0.3814, 0.3548, 0.3433, 0.3350, 0.3286, 0.3122, 0.3365, 0.3547]

    # --- Plot Setup ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Colours
    bar_colour_r2 = '#1f77b4'
    bar_colour_rmse = '#ff7f0e'
    baseline_colour = '#d62728'

    # --- Plot 1: Adjusted R-Squared ---
    ax1.bar(channels, r2_adj, color=bar_colour_r2, alpha=0.8, edgecolor='black')
    
    # Baseline line
    ax1.axhline(y=baseline_r2, color=baseline_colour, linestyle='--', linewidth=2, 
                label=f'Baseline ({baseline_r2:.4f})')
    
    ax1.set_title(r'Impact of Channel Removal on Adjusted $R^2$', fontsize=14)
    ax1.set_xlabel('Channel Removed', fontsize=12)
    ax1.set_ylabel(r'$R^2_{adj}$', fontsize=12)
    ax1.set_xticks(channels)
    
    # Dynamically set y-limits for better visual impact
    ax1.set_ylim([min(r2_adj) - 0.02, baseline_r2 + 0.01])
    ax1.grid(axis='y', linestyle=':', alpha=0.7)
    ax1.legend(loc='upper right')

    # --- Plot 2: RMSE ---
    ax2.bar(channels, rmse, color=bar_colour_rmse, alpha=0.8, edgecolor='black')
    
    # Baseline line
    ax2.axhline(y=baseline_rmse, color=baseline_colour, linestyle='--', linewidth=2, 
                label=f'Baseline ({baseline_rmse:.4f})')
    
    ax2.set_title('Impact of Channel Removal on RMSE', fontsize=14)
    ax2.set_xlabel('Channel Removed', fontsize=12)
    ax2.set_ylabel('RMSE', fontsize=12)
    ax2.set_xticks(channels)
    
    # Dynamically set y-limits
    ax2.set_ylim([baseline_rmse - 0.005, max(rmse) + 0.005])
    ax2.grid(axis='y', linestyle=':', alpha=0.7)
    ax2.legend(loc='upper right')

    # --- Final Formatting ---
    plt.tight_layout()
    # plt.savefig('Leave_One_Out_Importance.png', dpi=300)
    plt.show()

if __name__ == "__main__":
    plot_leave_one_out_importance()