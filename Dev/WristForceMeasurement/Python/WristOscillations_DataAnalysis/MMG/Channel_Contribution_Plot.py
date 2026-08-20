import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
from matplotlib.colors import Normalize
import matplotlib.cm as cm

def plot_spatial_channel_importance():
    # --- Data Definition ---
    baseline_rmse = 0.2417

#       -> Temporarily dropping Sensor  0 | Adj R² = 0.7231, RMSE = 0.2837
#   -> Temporarily dropping Sensor  1 | Adj R² = 0.7392, RMSE = 0.2753
#   -> Temporarily dropping Sensor  2 | Adj R² = 0.7815, RMSE = 0.2520
#   -> Temporarily dropping Sensor  3 | Adj R² = 0.7931, RMSE = 0.2452
#   -> Temporarily dropping Sensor  4 | Adj R² = 0.7842, RMSE = 0.2504
#   -> Temporarily dropping Sensor  5 | Adj R² = 0.7439, RMSE = 0.2728
#   -> Temporarily dropping Sensor  6 | Adj R² = 0.7489, RMSE = 0.2701
#   -> Temporarily dropping Sensor  7 | Adj R² = 0.7854, RMSE = 0.2497
#   -> Temporarily dropping Sensor  8 | Adj R² = 0.7517, RMSE = 0.2687
#   -> Temporarily dropping Sensor  9 | Adj R² = 0.7245, RMSE = 0.2830
#   -> Temporarily dropping Sensor 10 | Adj R² = 0.7782, RMSE = 0.2539
#   -> Temporarily dropping Sensor 11 | Adj R² = 0.7786, RMSE = 0.2536
#   -> Temporarily dropping Sensor 12 | Adj R² = 0.7560, RMSE = 0.2663
#   -> Temporarily dropping Sensor 13 | Adj R² = 0.7644, RMSE = 0.2617
#   -> Temporarily dropping Sensor 14 | Adj R² = 0.7203, RMSE = 0.2851
#   -> Temporarily dropping Sensor 15 | Adj R² = 0.7651, RMSE = 0.2613
    
    rmse = [0.2753, 0.2520, 0.2452, 0.2504, 0.2728, 0.2701, 0.2497,
            0.2687, 0.2830, 0.2539, 0.2536, 0.2663, 0.2617, 0.2851, 0.2613, 0.2837]  # Corrected

    # Calculate absolute increases (the "Importance" of each channel)
    # Larger increase in RMSE = higher channel contribution / more critical channel
    rmse_increases = {ch: rmse[ch-1] - baseline_rmse for ch in range(1, 17)}

    # --- Grid Spatial Configuration ---
    # Rows: 0 (top), 1 (middle), 2 (bottom)
    # Columns: 0 to 8 (Col 4 is the Yellow Separator)
    layout_coords = {
        # Bottom Band (Green)
        5: (0, 1), 4: (0, 2),
        8: (1, 0), 7: (1, 1), 3: (1, 2), 2: (1, 3),
        6: (2, 1), 1: (2, 2),
        
        # Top Band (Blue)
        13: (0, 6), 12: (0, 7),
        16: (1, 5), 15: (1, 6), 11: (1, 7), 10: (1, 8),
        14: (2, 6), 9: (2, 7)
    }


    # Cleaned labels by removing the asterisk '*' symbols
    chan_labels = {i: str(i) for i in range(1, 17)}

    # Setup colours for background frames
    yellow_colour = '#FFFD00'
    inactive_colour = '#F5F5F5'

    # --- Plot Layout ---
    fig, ax = plt.subplots(figsize=(13, 6))
    fig.suptitle('RMSE Change on MMG Channel Removal', fontsize=15, fontweight='bold', y=0.98)

    # Simple function to determine text colour depending on background brightness
    def get_contrast_colour(rgba_val):
        # Calculate luminance
        r, g, b, _ = rgba_val
        luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
        return 'white' if luminance < 0.52 else 'black'

    # Helper to draw grid heatmap
    def draw_heatmap_grid(ax, channel_data, cmap_name, title, data_label_prefix, min_val, max_val, unit=""):
        nrows, ncols = 3, 9
        ax.set_xlim(0, ncols)
        ax.set_ylim(nrows, 0) # Inverted Y so Row 0 is at top
        ax.set_aspect('equal')
        ax.axis('off')

        # Colour map normalisation
        cmap = cm.get_cmap(cmap_name)
        norm = Normalize(vmin=min_val, vmax=max_val)

        # Draw Title
        ax.set_title(title, fontsize=12, fontweight='bold', pad=12)

        # Draw physical background bounds with reduced text
        # Bottom Band outline (Cols 0 to 3)
        bottom_outline = patches.Rectangle((0, 0), 4, 3, linewidth=2, edgecolor='#2ca02c', facecolor='none', linestyle='-')
        ax.add_patch(bottom_outline)
        ax.text(2, -0.15, "Extension Sensor (Ch 1-8)", color='#2ca02c', ha='center', fontweight='bold', fontsize=11)

        # Top Band outline (Cols 5 to 8)
        top_outline = patches.Rectangle((5, 0), 4, 3, linewidth=2, edgecolor='#1f77b4', facecolor='none', linestyle='-')
        ax.add_patch(top_outline)
        ax.text(7, -0.15, "Flexion Sensor (Ch 9-16)", color='#1f77b4', ha='center', fontweight='bold', fontsize=11)

        # Draw Cells
        for r in range(nrows):
            for c in range(ncols):
                

                # Find if a channel is positioned at this coord
                matching_chan = None
                for ch, coords in layout_coords.items():
                    if coords == (r, c):
                        matching_chan = ch
                        break

                if matching_chan is not None:
                    # Retrieve value
                    val = channel_data[matching_chan]
                    face_colour = cmap(norm(val))
                    text_colour = get_contrast_colour(face_colour)

                    # Highlight extreme configurations
                    # is_best = (val == max_val)
                    border_width = 1.0
                    border_colour = 'black'

                    rect = patches.Rectangle((c, r), 1, 1, facecolor=face_colour, edgecolor=border_colour, linewidth=border_width)
                    ax.add_patch(rect)

                    # Labels (simplified text display)
                    lbl = chan_labels[matching_chan]
                    ax.text(c + 0.5, r + 0.35, f"Ch {lbl}", ha='center', va='center', 
                            color=text_colour, fontweight='bold', fontsize=11)
                    ax.text(c + 0.5, r + 0.65, f"{data_label_prefix}{val:.4f}{unit}", ha='center', va='center', 
                            color=text_colour, fontsize=9.5)
                    
                    # if is_best:
                    #     # Add a tiny star indicating critical element
                    #     ax.text(c + 0.9, r + 0.15, "★", ha='center', va='center', color='red', fontsize=12)
                else:
                    # Inactive placeholder spaces to preserve forearm sleeve structural mesh
                    rect = patches.Rectangle((c, r), 1, 1, facecolor=inactive_colour, edgecolor='#CCCCCC', linewidth=0.5, linestyle='--')
                    ax.add_patch(rect)

        # Draw localised colourbar indicator
        sm = cm.ScalarMappable(cmap=cmap, norm=norm)
        sm.set_array([])
        cbar = fig.colorbar(sm, ax=ax, orientation='vertical', pad=0.02, shrink=0.75)
        cbar.ax.tick_params(labelsize=9)

    # Determine bounds dynamically for beautiful scaling contrast
    rmse_min, rmse_max = min(rmse_increases.values()), max(rmse_increases.values())

    # Draw configuration with minimized titles/prefixes
    draw_heatmap_grid(ax, rmse_increases, 'Oranges',
                      title=" ",
                      data_label_prefix="+ ", min_val=rmse_min, max_val=rmse_max, unit="")

    plt.tight_layout()
    plt.savefig('MMG_Sleeve_Spatial_RMSE.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    plot_spatial_channel_importance()