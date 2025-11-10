import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patches as patches
import matplotlib.ticker as mticker

plt.rcParams.update({'font.size': 10})

file_path = "HRS_selected_with_population_9grid.xlsx" # refer to Fig.1+2-HRS_info.xlsx
output_path = "heatmap.tiff"

df = pd.read_excel(file_path)
pop_cols = [f"pop_{i}" for i in range(1, 10)]
df[pop_cols] = df[pop_cols].apply(pd.to_numeric, errors="coerce")
df["local_x_in_cell"] = pd.to_numeric(df["local_x_in_cell"], errors="coerce")
df["local_y_in_cell"] = pd.to_numeric(df["local_y_in_cell"], errors="coerce")

def truncate_colormap(cmap, minval=0.05, maxval=0.9, n=256):
    colors = cmap(np.linspace(minval, maxval, n))
    return LinearSegmentedColormap.from_list(f"trunc_{cmap.name}_{minval}_{maxval}", colors)

base_cmap = plt.cm.Blues
cmap = truncate_colormap(base_cmap, 0.05, 0.80)

all_pops = df[pop_cols].to_numpy(dtype=float)
vmin, vmax = 0, np.nanmax(all_pops)
norm = mcolors.Normalize(vmin=vmin, vmax=vmax)

n_rows, n_cols = 4, 8
fig, axes = plt.subplots(n_rows, n_cols, figsize=(n_cols * 2, n_rows * 2.5))
n_sites = min(len(df), n_rows * n_cols)

labels_a = [f"a{i}" for i in range(1, 21)]
labels_b = [f"b{i}" for i in range(1, 9)]
labels_c = [f"c{i}" for i in range(1, 5)]
all_labels = labels_a + labels_b + labels_c

for i, (_, row) in enumerate(df.iterrows()):
    if i >= n_sites:
        break
    pops = row[pop_cols].values.astype(float).reshape(3, 3)
    col = i // n_rows
    row_pos = i % n_rows
    ax = axes[row_pos, col]
    im = ax.imshow(pops, cmap=cmap, norm=norm, origin='upper',
                   interpolation='nearest', extent=[0, 3, 0, 3], aspect='equal')
    for spine in ax.spines.values():
        spine.set_edgecolor("black")
        spine.set_linewidth(0.8)
    ax.text(1.5, -0.17, str(row["no"]),
            fontsize=10, ha='center', va='top', transform=ax.transData)
    lx = float(np.clip(row.get("local_x_in_cell", 0.5), 0.0, 1.0))
    ly = float(np.clip(row.get("local_y_in_cell", 0.5), 0.0, 1.0))
    x_plot, y_plot = 1 + lx, 1 + ly
    circle = patches.Circle(
        (x_plot, y_plot), radius=1,
        edgecolor="none", facecolor="red",
        alpha=0.08, linewidth=0, zorder=4
    )
    clip_box = patches.Rectangle((0, 0), 3, 3, transform=ax.transData)
    circle.set_clip_path(clip_box)
    ax.add_patch(circle)
    rect = patches.Rectangle(
        (1, 1), 1, 1,
        edgecolor="#f2f2f2", facecolor="none",
        linestyle="-", linewidth=1.0, zorder=5
    )
    ax.add_patch(rect)
    ax.scatter(
        x_plot, y_plot,
        marker="*", s=100,
        c="darkred", edgecolors="white", linewidths=0.8,
        zorder=10
    )
    pop5 = row["pop_5"]
    pop_rest = row[pop_cols].drop("pop_5").sum()
    ax.text(
        0.15, 0.1, f"Pop.: {pop5/1000:.1f}/{pop_rest/1000:.1f}",
        fontsize=9, color="black", ha="left", va="bottom",
        transform=ax.transData, zorder=7
    )
    label_text = all_labels[i]
    ax.text(
        0.05, 3.12, label_text,
        fontsize=10, fontweight='bold', color='black',
        ha='left', va='bottom', transform=ax.transData, zorder=10
    )
    ax.set_xticks([])
    ax.set_yticks([])

for j in range(n_sites, n_rows * n_cols):
    c = j // n_rows
    r = j % n_rows
    axes[r, c].axis('off')

cbar = fig.colorbar(
    im, ax=axes.ravel().tolist(),
    orientation='vertical',
    fraction=0.012,
    pad=0.04,
    label='Population (k)'
)
cbar.ax.set_position([
    cbar.ax.get_position().x0 + 0.019,
    cbar.ax.get_position().y0,
    cbar.ax.get_position().width,
    cbar.ax.get_position().height
])
cbar.ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, pos: f'{x/1000:.1f}'))
cbar.ax.tick_params(size=0)
cbar.outline.set_visible(False)
cbar.set_label('Population (k)', labelpad=14, fontsize=11)
for spine in cbar.ax.spines.values():
    spine.set_visible(True)
    spine.set_edgecolor("black")
    spine.set_linewidth(0.8)

plt.subplots_adjust(right=0.86, wspace=0.15, hspace=-0.15)

extra_col_gap = 0.0125
for idx, ax_col in enumerate(axes.T):
    for ax in ax_col:
        pos = ax.get_position()
        if idx >= 5:
            ax.set_position([pos.x0 + extra_col_gap, pos.y0, pos.width, pos.height])
        if idx >= 7:
            ax.set_position([pos.x0 + 2 * extra_col_gap, pos.y0, pos.width, pos.height])

plt.savefig(output_path, dpi=350, bbox_inches="tight", format="tiff")
plt.show()
