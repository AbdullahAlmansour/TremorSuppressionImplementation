import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Configure matplotlib to handle LaTeX math and serif font for the ESA report
plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm"
})

# Explicitly declare baseline values from the 16-sensor setup
baseline_r2 = 0.7990
baseline_rmse = 0.2417

# Data mapped from the terminal output
data = {
    'Excluded Sensor': [f'Ch {i}' for i in range(16)],
    'R2_adj': [0.7231, 0.7392, 0.7815, 0.7931, 0.7842, 0.7439, 0.7489, 0.7854, 
               0.7517, 0.7245, 0.7782, 0.7786, 0.7560, 0.7644, 0.7203, 0.7651],
    'RMSE': [0.2837, 0.2753, 0.2520, 0.2452, 0.2504, 0.2728, 0.2701, 0.2497, 
             0.2687, 0.2830, 0.2539, 0.2536, 0.2663, 0.2617, 0.2851, 0.2613]
}
df = pd.DataFrame(data)

# Extract colours to match previous plots
bar_colour_r2 = '#1f77b4'
bar_colour_rmse = '#ff7f0e'
baseline_colour = '#d62728'

# Set up the figure (wider to accommodate 16 bars)
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

# --- Plot 1: Adjusted R-squared ---
# Sort worst to best to show the most critical sensors on the left
df_r2 = df.sort_values('R2_adj', ascending=True).reset_index(drop=True)

bars1 = axes[0].bar(df_r2['Excluded Sensor'], df_r2['R2_adj'], color=bar_colour_r2, 
                    alpha=0.8, edgecolor='black', width=0.6)

axes[0].axhline(y=baseline_r2, color=baseline_colour, linestyle='--', linewidth=2.5, 
                label=r'Baseline ($\mathbf{X}_{all}$)')

axes[0].set_title('Impact of Sensor Exclusion on Adjusted $R^2$', fontsize=15, pad=15)
axes[0].set_ylabel('Adjusted $R^2$', fontsize=13)
axes[0].set_xlabel('Excluded Sensor', fontsize=13)
axes[0].set_ylim(0.70, 0.82) # Adjusted limits to highlight the variance
axes[0].legend(loc='upper left', fontsize=11, frameon=True, edgecolor='black')

axes[0].set_xticks(range(len(df_r2['Excluded Sensor'])))
axes[0].set_xticklabels(df_r2['Excluded Sensor'], rotation=45, ha='right', fontsize=11) 

for bar in bars1:
    yval = bar.get_height()
    axes[0].text(bar.get_x() + bar.get_width()/2, yval + 0.001, f'{yval:.3f}', 
                 ha='center', va='bottom', fontsize=9, rotation=90)

# --- Plot 2: RMSE ---
# Sort worst (highest error) to best to keep critical sensors on the left
df_rmse = df.sort_values('RMSE', ascending=False).reset_index(drop=True)

bars2 = axes[1].bar(df_rmse['Excluded Sensor'], df_rmse['RMSE'], color=bar_colour_rmse, 
                    alpha=0.8, edgecolor='black', width=0.6)

axes[1].axhline(y=baseline_rmse, color=baseline_colour, linestyle='--', linewidth=2.5, 
                label=r'Baseline ($\mathbf{X}_{all}$)')

axes[1].set_title('Impact of Sensor Exclusion on RMSE', fontsize=15, pad=15)
axes[1].set_ylabel('RMSE (Degrees)', fontsize=13)
axes[1].set_xlabel('Excluded Sensor', fontsize=13)
axes[1].set_ylim(0.23, 0.295) # Adjusted limits
axes[1].legend(loc='upper right', fontsize=11, frameon=True, edgecolor='black')

axes[1].set_xticks(range(len(df_rmse['Excluded Sensor'])))
axes[1].set_xticklabels(df_rmse['Excluded Sensor'], rotation=45, ha='right', fontsize=11)

for bar in bars2:
    yval = bar.get_height()
    axes[1].text(bar.get_x() + bar.get_width()/2, yval + 0.001, f'{yval:.3f}', 
                 ha='center', va='bottom', fontsize=9, rotation=90)

plt.tight_layout()
# plt.savefig('HDMMG_16Ch_Ablation.png', dpi=300, bbox_inches='tight')
plt.show()