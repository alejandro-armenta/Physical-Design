
import matplotlib.pyplot as plt
import matplotlib.patches as patches

import os
os.environ["QT_QPA_PLATFORM"] = "xcb"


def plot_packed_floorplan(packed_blocks, total_w, total_h):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    colors = ["#B3CDE3", "#CCEBC5", "#FBB4AE", "#DECBE4", "#FED9A6", "#FFFFCC"]

    for idx, (name, (x1, y1, x2, y2)) in enumerate(packed_blocks.items()):
        w, h = x2 - x1, y2 - y1
        rect = patches.Rectangle(
            (x1, y1),
            w,
            h,
            linewidth=2,
            edgecolor="#111111",
            facecolor=colors[idx % len(colors)],
        )
        ax.add_patch(rect)
        ax.text(
            x1 + w / 2,
            y1 + h / 2,
            f"{name}\n({x1},{y1})",
            ha="center",
            va="center",
            fontsize=11,
            fontweight="bold",
        )

    ax.set_xlim(0, total_w)
    ax.set_ylim(0, total_h)
    ax.set_xticks(range(0, total_w + 1, 2))
    ax.set_yticks(range(0, total_h + 1, 1))
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.set_aspect("equal")
    ax.set_title(
        f"Packed Floorplan (W = {total_w}, H = {total_h}, Area = {total_w * total_h})",
        fontsize=12,
        fontweight="bold",
        pad=10,
    )

    plt.tight_layout()
    plt.savefig('image.png')
