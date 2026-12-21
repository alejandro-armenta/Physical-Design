from matplotlib import pyplot as plt
import os
os.environ["QT_QPA_PLATFORM"] = "xcb"


class Block():

    def __init__(self, name, orientations):
        self.name = name

        a = [(w, h, {name: (w, h)}) for w, h in orientations]

        self.points = self._prune(a)

    # no tiene el self, es un metodo estatico interno para su data

    @staticmethod
    def _prune(points):

        # print(points)

        # these are the sort ordering by width first then by height ascending both solo si hay colision se llama a height ordering

        points.sort(key=lambda p: (p[0], p[1]))

        pruned = []

        for w, h, trace in points:
            # print(w, h, trace)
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
    plt.savefig("image.png")


# stack two blocks vertically

# siempre necesitas los dos porque puedes sacar uno mejor de ese lado
# son lados diferentes tienes que probrar los dos lados
# tanto composicion vertical como horizontal

def combine_vertical(shape1, shape2):
    """

    when one sub floorplan sits on top of another

    the width is max with of a width of b

    """

    i = 0
    j = 0

    combined = []

    while i < len(shape1) and j < len(shape2):

        w1, h1, tr1 = shape1[i]
        w2, h2, tr2 = shape2[j]

        w = max(w1, w2)

        sum_heights = h1 + h2

        # siempre anades el mas pequeno porque no hay nada mas

        combined.append((w, sum_heights, {**tr1, **tr2}))

        # siempre se avanza el mas pequeno no tiene sentido avanzar el mas grande no conseguirias nada

        if w1 < w2:
            i += 1

        elif w2 < w1:
            j += 1

        # si son iguales se avanzan los dos
        else:
            i += 1
            j += 1

        # aqui se mueven los punteros

    # aqui lo hizo mas o menos porque solo checo 2 pares
    pruned = Block._prune(combined)

    # for w, h, trace in pruned:
    # print(f"Width of superblock: {w}\nHeight of superblock: {h}\nSub blocks merged: {trace}\n")

    return pruned


def combine_horizontal(shape1, shape2):
    """

    when one sub floorplan sits on top of another

    the width is max with of a width of b

    """

    # print(shape1)
    # print(shape2)

    i = 0
    j = 0

    combined = []

    while i < len(shape1) and j < len(shape2):

        w1, h1, tr1 = shape1[i]
        w2, h2, tr2 = shape2[j]

        h = max(h1, h2)

        sum_widths = w1 + w2

        combined.append((sum_widths, h, {**tr1, **tr2}))

        # siempre se avanza el mas grande es el que tiene el width mas pequeno
        # estas avanzando el del width mas pequeno
        # te perderias porque ese es el mas pequeno

        if h1 > h2:
            i += 1

        elif h2 > h1:
            j += 1

        else:
            i += 1
            j += 1

        # aqui se mueven los punteros

    # aqui lo hizo mas o menos porque solo checo 2 pares
    pruned = Block._prune(combined)

    # for w, h, trace in pruned:
    # print(f"Width of superblock: {w}\nHeight of superblock: {h}\nSub blocks merged: {trace}\n")

    return pruned

    pass


def solve_slicing_tree(tree):

    # este es un leaf node

    if isinstance(tree, Block):
        return tree.points

    cut_type, left, right = tree

    # aqui busca en cada rama hasta llegar al leaf

    left_shape = solve_slicing_tree(left)

    right_shape = solve_slicing_tree(right)

    # se reinjecta y se recombina

    if cut_type == 'H':
        # aqui significa que esta cortado horizontalmente
        # la composicion vertical
        return combine_vertical(left_shape, right_shape)

    elif cut_type == 'V':
        # la composicion horizontal
        return combine_horizontal(left_shape, right_shape)

    else:
        raise ValueError(f"Unknown cut type:{cut_type}")


def compute_coordinates(tree, orientations, x=0, y=0):
    # Step 1: Base case (leaf node / individual Block)

    if isinstance(tree, Block):
        w, h = orientations[tree.name]
        return {tree.name: (x, y, w, h)}, w, h

    # Step 2: Unpack the internal cut node
    cut_type, left, right = tree

    # Step 3: Place the left/bottom subtree at the current (x, y) origin
    left_coords, lw, lh = compute_coordinates(left, orientations, x, y)

    # Step 4: Offset the right/top subtree based on the cut direction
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
    plt.show()
