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

    # es una lista de tuples
    # print(shape1)
    # print(shape2)

    i = 0
    j = 0

    # solo se fija en los corner points generados

    combined = []

    # ya no hay posibilidad de combinacion y se rompe el ciclo
    # para asi conseguir las combinaciones mas chiquitas

    while i < len(shape1) and j < len(shape2):

        # este es el selector de objectos
        w1, h1, tr1 = shape1[i]
        w2, h2, tr2 = shape2[j]

        # aqui se hacen los calculos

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


def combine_horizontal(left_shape, right_shape): pass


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
