import matplotlib.pyplot as plt
import matplotlib.patches as patches


class Block:
    def __init__(self, name, orientations):
        """
        orientations: list of (width, height) tuples
        """
        self.name = name
        self.points = self._prune([
            (w, h, {name: (w, h)}) for w, h in orientations
        ])

    @staticmethod
    def _prune(points):
        """Keep only non-dominated corner points (width increases, height decreases)."""
        points.sort(key=lambda p: (p[0], p[1]))
        pruned = []
        for w, h, trace in points:
            if not pruned:
                pruned.append((w, h, trace))
            elif w > pruned[-1][0] and h < pruned[-1][1]:
                pruned.append((w, h, trace))
        return pruned


def combine_vertical(shape1, shape2):
    """Stack two blocks vertically (Horizontal cut 'H')."""
    i, j = 0, 0
    combined = []
    while i < len(shape1) and j < len(shape2):
        w1, h1, tr1 = shape1[i]
        w2, h2, tr2 = shape2[j]
        combined.append((max(w1, w2), h1 + h2, {**tr1, **tr2}))
        if w1 < w2:
            i += 1
        elif w2 < w1:
            j += 1
        else:
            i += 1
            j += 1
    return Block._prune(combined)


def combine_horizontal(shape1, shape2):
    """Place two blocks side-by-side (Vertical cut 'V')."""
    i, j = 0, 0
    combined = []
    while i < len(shape1) and j < len(shape2):
        w1, h1, tr1 = shape1[i]
        w2, h2, tr2 = shape2[j]
        combined.append((w1 + w2, max(h1, h2), {**tr1, **tr2}))
        if h1 > h2:
            i += 1
        elif h2 > h1:
            j += 1
        else:
            i += 1
            j += 1
    return Block._prune(combined)


def solve_slicing_tree(tree):
    """Recursively evaluates a slicing tree and returns valid corner points."""
    if isinstance(tree, Block):
        return tree.points

    cut_type, left, right = tree
    left_shape = solve_slicing_tree(left)
    right_shape = solve_slicing_tree(right)

    if cut_type == 'H':
        return combine_vertical(left_shape, right_shape)
    elif cut_type == 'V':
        return combine_horizontal(left_shape, right_shape)
    else:
        raise ValueError(f"Unknown cut type: {cut_type}")


def compute_coordinates(tree, orientations, x=0, y=0):
    """Top-down pass: assigns (x, y, w, h) to each block based on chosen orientations."""
    if isinstance(tree, Block):
        w, h = orientations[tree.name]
        return {tree.name: (x, y, w, h)}, w, h

    cut_type, left, right = tree
    left_coords, lw, lh = compute_coordinates(left, orientations, x, y)

    if cut_type == 'V':
        right_coords, rw, rh = compute_coordinates(right, orientations, x + lw, y)
        return {**left_coords, **right_coords}, lw + rw, max(lh, rh)
    elif cut_type == 'H':
        right_coords, rw, rh = compute_coordinates(right, orientations, x, y + lh)
        return {**left_coords, **right_coords}, max(lw, rw), lh + rh


def plot_shape_and_floorplan(shape_points, coords, best_w, best_h, tree_label="Winning Tree"):
    """
    Plots two subplots side-by-side:
      Left:  Combined shape function staircase with corner points & feasible region.
      Right: Packed floorplan with exact block coordinates and bounding box.
    """
    fig, (ax_shape, ax_plan) = plt.subplots(1, 2, figsize=(13, 5))

    # ==========================================
    # LEFT SUBPLOT: Shape Function Staircase
    # ==========================================
    widths = [p[0] for p in shape_points]
    heights = [p[1] for p in shape_points]

    max_w = max(widths) + 2
    max_h = max(heights) + 2

    # Build staircase coordinates (extends vertically up at min_w and horizontally right at min_h)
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

    # Shade feasible region above and to the right of the staircase
    ax_shape.fill_between(stair_w, stair_h, max_h, color='#4e79a7',
                          alpha=0.15, label="Feasible Bounding Boxes")
    ax_shape.plot(stair_w, stair_h, color='#4e79a7', linewidth=2.5, label="Shape Function h(w)")

    # Plot all corner points and annotate their areas
    ax_shape.scatter(widths, heights, color='#4e79a7', s=70, zorder=4)
    for w, h, _ in shape_points:
        is_best = (w == best_w and h == best_h)
        offset_y = 0.25 if not is_best else 0.35
        ax_shape.annotate(
            f"({w}, {h})\nArea={w*h}",
            xy=(w, h),
            xytext=(w + 0.15, h + offset_y),
            fontsize=9,
            fontweight='bold' if is_best else 'normal',
            color='crimson' if is_best else '#222222'
        )

    # Highlight the optimal minimum-area point
    ax_shape.scatter([best_w], [best_h], color='crimson', s=130, zorder=5,
                     label=f"Optimal ({best_w}×{best_h}, Area={best_w*best_h})")

    ax_shape.set_xlim(0, max_w)
    ax_shape.set_ylim(0, max_h)
    ax_shape.set_xticks(range(0, max_w + 1))
    ax_shape.set_yticks(range(0, max_h + 1))
    ax_shape.grid(True, linestyle=':', alpha=0.6)
    ax_shape.set_xlabel("Total Width (w)")
    ax_shape.set_ylabel("Total Height (h)")
    ax_shape.set_title(f"Combined Shape Function ({tree_label})")
    ax_shape.legend(loc="upper right", fontsize=9)

    # ==========================================
    # RIGHT SUBPLOT: Packed Floorplan Layout
    # ==========================================
    bounding_box = patches.Rectangle(
        (0, 0), best_w, best_h,
        linewidth=2, edgecolor='crimson', facecolor='#f8f9fa', linestyle='--'
    )
    ax_plan.add_patch(bounding_box)

    colors = ['#4e79a7', '#f28e2b', '#59a14f', '#76b7b2', '#edc948', '#b07aa1']
    for idx, (name, (x, y, w, h)) in enumerate(coords.items()):
        rect = patches.Rectangle(
            (x, y), w, h,
            linewidth=1.5, edgecolor='black',
            facecolor=colors[idx % len(colors)], alpha=0.85
        )
        ax_plan.add_patch(rect)
        ax_plan.text(
            x + w / 2, y + h / 2,
            f"{name}\n({w} × {h})",
            ha='center', va='center',
            color='white', fontweight='bold', fontsize=11
        )

    ax_plan.set_xlim(-0.5, best_w + 0.5)
    ax_plan.set_ylim(-0.5, best_h + 0.5)
    ax_plan.set_xticks(range(0, best_w + 1))
    ax_plan.set_yticks(range(0, best_h + 1))
    ax_plan.set_aspect('equal')
    ax_plan.grid(True, linestyle=':', alpha=0.6)
    ax_plan.set_xlabel("Width (X)")
    ax_plan.set_ylabel("Height (Y)")
    ax_plan.set_title(f"Packed Floorplan — {best_w} × {best_h} (Area = {best_w * best_h})")

    plt.tight_layout()
    plt.savefig("image.png")


# ==========================================
# Example Usage
# ==========================================
if __name__ == "__main__":
    a = Block("a", [(1, 3), (3, 1)])
    b = Block("b", [(2, 2), (4, 1)])

    # Evaluate candidate trees and store their full shape functions
    tree_results = {}
    for label, tree in [("H-cut (Stacked)", ('H', a, b)), ("V-cut (Side-by-Side)", ('V', a, b))]:
        tree_results[label] = (tree, solve_slicing_tree(tree))

    # Find overall minimum-area solution across all trees
    best_label, best_tree, best_shape, best_w, best_h, best_trace = min(
        (
            (label, tree, shape, w, h, trace)
            for label, (tree, shape) in tree_results.items()
            for w, h, trace in shape
        ),
        key=lambda item: item[3] * item[4]
    )

    # Compute exact coordinates and plot both subplots
    block_coords, total_w, total_h = compute_coordinates(best_tree, best_trace)
    plot_shape_and_floorplan(best_shape, block_coords, total_w, total_h, tree_label=best_label)
