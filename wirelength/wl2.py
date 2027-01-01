import matplotlib.patches as patches
import matplotlib.pyplot as plt


def manhattan_distance(p1: tuple[int, int], p2: tuple[int, int]) -> int:
    """Compute L1 (Manhattan) distance between two (x, y) grid coordinates."""
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def compute_rmst(
    net_pins: list[str], pin_coords: dict[str, tuple[int, int]]
) -> tuple[int, list[tuple[str, str, int]]]:
    """Compute the RMST for a net using Prim's algorithm."""
    if len(net_pins) <= 1:
        return 0, []

    visited = {net_pins[0]}
    unvisited = set(net_pins[1:])
    total_length = 0
    mst_edges = []

    while unvisited:
        best_edge = None
        min_dist = float("inf")

        for u in visited:
            for v in unvisited:
                dist = manhattan_distance(pin_coords[u], pin_coords[v])
                if dist < min_dist:
                    min_dist = dist
                    best_edge = (u, v, dist)

        u, v, dist = best_edge
        visited.add(v)
        unvisited.remove(v)
        total_length += dist
        mst_edges.append(best_edge)

    return total_length, mst_edges


def total_weighted_wirelength(
    nets: dict[str, list[str]],
    weights: dict[str, int],
    pin_coords: dict[str, tuple[int, int]],
) -> tuple[int, dict[str, list[tuple[str, str, int]]]]:
    """Compute total weighted RMST wirelength L(P) and return MST edges per net."""
    total_lp = 0
    all_edges = {}

    for net_name, pins in nets.items():
        rmst_len, edges = compute_rmst(pins, pin_coords)
        weighted_len = weights[net_name] * rmst_len
        total_lp += weighted_len
        all_edges[net_name] = edges

        edge_str = " + ".join(f"d_M({u},{v})[{d}]" for u, v, d in edges)
        print(
            f"L({net_name}) = {edge_str} = {rmst_len}  |  Weighted:"
            f" {weights[net_name]} * {rmst_len} = {weighted_len}"
        )

    return total_lp, all_edges


def plot_rmst_grid(
    blocks: dict[str, tuple[float, float, float, float]],
    pin_coords: dict[str, tuple[int, int]],
    pin_labels: dict[str, tuple[float, float]],
    nets: dict[str, list[str]],
    all_edges: dict[str, list[tuple[str, str, int]]],
    total_lp: int,
    grid_size: tuple[int, int] = (6, 7),
):
    """Draw the placement grid, blocks, pins, and L-shaped RMST segments."""
    fig, ax = plt.subplots(figsize=(6, 7))
    cols, rows = grid_size

    # 1. Draw the 6x7 background grid
    ax.set_xlim(0, cols)
    ax.set_ylim(0, rows)
    ax.set_xticks(range(cols + 1))
    ax.set_yticks(range(rows + 1))
    ax.grid(True, which="both", color="#888888", linewidth=0.9, zorder=1)
    ax.set_aspect("equal")

    # 2. Draw blocks (a through f)
    for name, (x, y, w, h) in blocks.items():
        rect = patches.Rectangle(
            (x, y),
            w,
            h,
            facecolor="#f4b183",
            edgecolor="black",
            linewidth=1.1,
            zorder=2,
        )
        ax.add_patch(rect)
        ax.text(
            x + w / 2,
            y + h / 2,
            f"${name}$",
            ha="center",
            va="center",
            fontsize=13,
            fontweight="bold",
            zorder=3,
        )

    # 3. Draw L-shaped Manhattan routing segments for each RMST edge
    # Elbow orientation ('hv' = horizontal then vertical, 'vh' = vertical then horizontal)
    elbow_styles = {
        ("b1", "d2"): "hv",  # Matches the slide's horizontal-then-up L-shape
        ("e1", "f2"): "hv",  # Matches the slide's horizontal-then-up L-shape
    }

    for net_name, edges in all_edges.items():
        for u, v, _ in edges:
            x1, y1 = pin_coords[u]
            x2, y2 = pin_coords[v]

            if x1 == x2 or y1 == y2:
                # Straight horizontal or vertical wire
                ax.plot([x1, x2], [y1, y2], color="#c00000", linewidth=2.5, zorder=4)
            else:
                # L-shaped Manhattan wire
                mode = elbow_styles.get((u, v), elbow_styles.get((v, u), "hv"))
                if mode == "hv":
                    corner = (x2, y1)
                else:
                    corner = (x1, y2)
                ax.plot(
                    [x1, corner[0], x2],
                    [y1, corner[1], y2],
                    color="#c00000",
                    linewidth=2.5,
                    zorder=4,
                )

    # 4. Draw pins styled by net (N1: black, N2: white, N3: gray)
    net_styles = {
        "N1": {"facecolor": "black", "edgecolor": "black"},
        "N2": {"facecolor": "white", "edgecolor": "black"},
        "N3": {"facecolor": "#a6a6a6", "edgecolor": "black"},
    }

    for net_name, pin_list in nets.items():
        style = net_styles[net_name]
        for pin in pin_list:
            px, py = pin_coords[pin]
            ax.scatter(
                px,
                py,
                s=75,
                facecolor=style["facecolor"],
                edgecolor=style["edgecolor"],
                linewidth=1.1,
                zorder=5,
            )
            dx, dy = pin_labels[pin]
            base, sub = pin[0], pin[1]
            ax.text(
                px + dx,
                py + dy,
                f"${base}_{sub}$",
                fontsize=12,
                ha="center",
                va="center",
                zorder=6,
            )

    ax.set_title(
        f"RMST Routing & Total Weighted Wirelength $L(P) = {total_lp}$", pad=12, fontsize=12)
    plt.tight_layout()
    plt.savefig("image.png")


if __name__ == "__main__":
    # Block definitions: (x, y, width, height) matching the slide's 6x7 grid
    blocks = {
        "a": (0.2, 5.1, 0.8, 1.7),
        "b": (0.2, 1.2, 0.8, 1.7),
        "c": (2.1, 6.0, 1.8, 0.7),
        "d": (2.1, 3.2, 1.8, 0.7),
        "e": (3.1, 0.2, 1.8, 0.7),
        "f": (5.0, 2.2, 0.7, 2.7),
    }

    # Exact grid coordinates of pins
    pins = {
        "a1": (1, 6), "b1": (1, 2), "d2": (3, 3),  # Net N1
        "c1": (3, 6), "d1": (3, 4), "f1": (5, 4),  # Net N2
        "e1": (4, 1), "f2": (5, 3),                # Net N3
    }

    # Label offsets (dx, dy) so text sits cleanly next to each pin without overlapping wires
    pin_label_offsets = {
        "a1": (0.35, 0.25),
        "b1": (0.35, -0.35),
        "c1": (0.35, -0.35),
        "d1": (-0.35, 0.35),
        "d2": (-0.35, -0.35),
        "e1": (-0.35, 0.35),
        "f1": (-0.35, 0.35),
        "f2": (-0.35, -0.35),
    }

    nets = {
        "N1": ["a1", "b1", "d2"],
        "N2": ["c1", "d1", "f1"],
        "N3": ["e1", "f2"],
    }
    net_weights = {"N1": 2, "N2": 4, "N3": 1}

    lp, mst_edges = total_weighted_wirelength(nets, net_weights, pins)
    print(f"\nTotal Weighted Wirelength L(P) = {lp}")

    plot_rmst_grid(blocks, pins, pin_label_offsets, nets, mst_edges, lp)
