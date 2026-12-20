import matplotlib.pyplot as plt


class Block:
    def __init__(self, name, orientations):
        self.name = name
        self.points = self._prune([
            (w, h, {name: (w, h)}) for w, h in orientations
        ])

    @staticmethod
    def _prune(points):
        points.sort(key=lambda p: (p[0], p[1]))
        pruned = []
        for w, h, trace in points:
            if not pruned:
                pruned.append((w, h, trace))
            elif w > pruned[-1][0] and h < pruned[-1][1]:
                pruned.append((w, h, trace))
        return pruned


def _draw_staircase(ax, shape_points, label, color, max_w, max_h):
    """Helper to draw a single staircase curve, shaded feasible region, and corner dots."""
    widths = [p[0] for p in shape_points]
    heights = [p[1] for p in shape_points]

    stair_w = [widths[0]]
    stair_h = [max_h]
    for idx in range(len(widths)):
        stair_w.append(widths[idx])
        stair_h.append(heights[idx])
        if idx + 1 < len(widths):
            stair_w.append(widths[idx + 1])
            stair_h.append(heights[idx])
    stair_w.append(max_w)
    stair_h.append(heights[-1])

    ax.fill_between(stair_w, stair_h, max_h, color=color, alpha=0.15)
    ax.plot(stair_w, stair_h, color=color, linewidth=2.5, label=label)
    ax.scatter(widths, heights, color=color, s=75, zorder=4)

    for w, h in zip(widths, heights):
        ax.annotate(
            f"({w}, {h})",
            xy=(w, h),
            xytext=(w + 0.15, h + 0.2),
            fontsize=10,
            fontweight='bold',
            color=color
        )


def plot_individual_shapes(blocks):
    """Plots individual shape functions side-by-side plus an overlaid comparison."""
    colors = ['#4e79a7', '#f28e2b', '#59a14f', '#e15759']
    n = len(blocks)

    # Shared axis limits across all plots for easy visual comparison
    all_w = [p[0] for b in blocks for p in b.points]
    all_h = [p[1] for b in blocks for p in b.points]
    max_w = max(all_w) + 2
    max_h = max(all_h) + 2

    fig, axes = plt.subplots(1, n + 1, figsize=(5 * (n + 1), 4.5))

    # Individual subplots for each block
    for idx, block in enumerate(blocks):
        ax = axes[idx]
        color = colors[idx % len(colors)]
        _draw_staircase(ax, block.points, f"Block {block.name}", color, max_w, max_h)
        ax.set_title(f"Shape Function: Block {block.name}")

    # Final subplot: Overlaid comparison of all blocks
    ax_overlay = axes[-1]
    for idx, block in enumerate(blocks):
        color = colors[idx % len(colors)]
        _draw_staircase(ax_overlay, block.points, f"Block {block.name}", color, max_w, max_h)
    ax_overlay.set_title("Overlaid Comparison (a vs. b)")
    ax_overlay.legend(loc="upper right")

    for ax in axes:
        ax.set_xlim(0, max_w)
        ax.set_ylim(0, max_h)
        ax.set_xticks(range(0, max_w + 1))
        ax.set_yticks(range(0, max_h + 1))
        ax.grid(True, linestyle=':', alpha=0.6)
        ax.set_xlabel("Width (w)")
        ax.set_ylabel("Height (h)")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    a = Block("a", [(1, 3), (3, 1)])
    b = Block("b", [(2, 2), (4, 1)])

    plot_individual_shapes([a, b])
