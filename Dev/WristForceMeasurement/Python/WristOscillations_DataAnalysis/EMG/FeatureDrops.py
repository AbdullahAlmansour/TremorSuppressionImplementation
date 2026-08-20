import pandas as pd
import matplotlib.pyplot as plt

# Configure matplotlib to handle LaTeX math bolding properly
plt.rcParams['mathtext.fontset'] = 'cm'

# Explicitly declare baseline values
baseline_rmse = 0.2077

# Data mapped to the defined notation
data = {
    'Excluded Feature': [r'$\mathbf{M}$', r'$\mathbf{S}$', r'$\mathbf{P}$'],
    'RMSE': [0.2256, 0.2402, 0.3276]
}
df = pd.DataFrame(data)

# Extract colors from user style guide
bar_colour_rmse = '#ff7f0e'
baseline_colour = '#d62728'

# Set up the figure for a single plot
fig, ax = plt.subplots(figsize=(8, 6))

# Sort by RMSE value for visual clarity
df_rmse = df.sort_values('RMSE', ascending=False).reset_index(drop=True)

# Plot the bars
bars = ax.bar(df_rmse['Excluded Feature'], df_rmse['RMSE'], color=bar_colour_rmse, 
              alpha=0.8, edgecolor='black', width=0.5)

# Add the Baseline horizontal line
ax.axhline(y=baseline_rmse, color=baseline_colour, linestyle='--', linewidth=2.5, 
           label=r'Baseline ($\mathbf{X}$)')

# Formatting and aesthetics
ax.set_title('Impact of Feature Exclusion on RMSE', fontsize=16, pad=15)
ax.set_ylabel('RMSE', fontsize=14)
ax.set_xlabel('Excluded Feature', fontsize=14)
ax.set_ylim(0, 0.4)
ax.legend(fontsize=12, loc='upper right', frameon=True, facecolor='white', edgecolor='black')

# Format tick labels explicitly
ax.set_xticks(range(len(df_rmse['Excluded Feature'])))
ax.set_xticklabels(df_rmse['Excluded Feature'], fontsize=14)

# Add value labels to bars
for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, yval + 0.01, f'{yval:.4f}', 
            ha='center', va='bottom', fontsize=12)

plt.tight_layout()
plt.show()