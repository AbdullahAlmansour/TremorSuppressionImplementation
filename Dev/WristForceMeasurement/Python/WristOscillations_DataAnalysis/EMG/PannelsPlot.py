import pandas as pd
import matplotlib.pyplot as plt

# Configure matplotlib to handle LaTeX math and serif font
plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm"
})

# Baseline RMSE
baseline_rmse = 0.2077

# Data: Channels 0-7 RMSE values
data = {
    'Excluded Channel': [f'Ch {i}' for i in range(8)],
    'RMSE': [0.2322, 0.2120, 0.2326, 0.2116, 0.2142, 0.2166, 0.2301, 0.2209]
}
df = pd.DataFrame(data)

# Extract colors from your style guide
bar_colour_rmse = '#ff7f0e'
baseline_colour = '#d62728'

# Set up the figure
fig, ax = plt.subplots(figsize=(10, 6))

# Sort data for clear visualization
df_sorted = df.sort_values('RMSE', ascending=False).reset_index(drop=True)

# Plot bars
bars = ax.bar(df_sorted['Excluded Channel'], df_sorted['RMSE'], color=bar_colour_rmse, alpha=0.8, edgecolor='black', width=0.5)

# Add the Baseline horizontal line
ax.axhline(y=baseline_rmse, color=baseline_colour, linestyle='--', linewidth=2.5, label=r'Baseline ($\mathbf{X}_{all}$)')

# Formatting
ax.set_title('Impact of Channel Exclusion on RMSE', fontsize=16, pad=15)
ax.set_ylabel('RMSE', fontsize=14)
ax.set_xlabel('Excluded Channel', fontsize=14)
ax.set_ylim(0.20, 0.24)
ax.legend(loc='upper right', fontsize=12, frameon=True, facecolor='white', edgecolor='black')

# Format tick labels
ax.tick_params(axis='x', labelsize=12)
ax.tick_params(axis='y', labelsize=12)

# Add value labels to bars
for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, yval + 0.0005, f'{yval:.4f}', ha='center', va='bottom', fontsize=10)

plt.tight_layout()
# plt.savefig('channel_ablation_rmse.png', dpi=300, bbox_inches='tight')
plt.show()