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

    return total_lp, all_edges


def compute_cut_sizes(
    all_edges: dict[str, list[tuple[str, str, int]]],
    pin_coords: dict[str, tuple[int, int]],
    v_cutlines: dict[str, float],
    h_cutlines: dict[str, float],
) -> dict:
    """
    Compute cut values psi_P(c) for vertical and horizontal cutlines under the
    RMST edge-crossing model, along with total crossings, X(P), and Y(P).
    """
    v_cuts = {name: 0 for name in v_cutlines}
    h_cuts = {name: 0 for name in h_cutlines}

    for net_name, edges in all_edges.items():
        for u, v, _ in edges:
            x1, y1 = pin_coords[u]
            x2, y2 = pin_coords[v]
            min_x, max_x = min(x1, x2), max(x1, x2)
            min_y, max_y = min(y1, y2), max(y1, y2)

            # A vertical cutline at x_c is crossed iff min_x < x_c < max_x
            for cname, xc in v_cutlines.items():
                if min_x < xc < max_x:
                    v_cuts[cname] += 1

            # A horizontal cutline at y_c is crossed iff min_y < y_c < max_y
            for cname, yc in h_cutlines.items():
                if min_y < yc < max_y:
                    h_cuts[cname] += 1

    total_crossings = sum(v_cuts.values()) + sum(h_cuts.values())
    x_p = max(v_cuts.values()) if v_cuts else 0
    y_p = max(h_cuts.values()) if h_cuts else 0

    return {
        "v_cuts": v_cuts,
        "h_cuts": h_cuts,
        "total_crossings": total_crossings,
        "X(P)": x_p,
        "Y(P)": y_p,
    }


def plot_rmst_with_cutlines(
    blocks: dict[str, tuple[float, float, float, float]],
    pin_coords: dict[str, tuple[int, int]],
    pin_labels: dict[str, tuple[float, float]],
    nets: dict[str, list[str]],
    all_edges: dict[str, list[tuple[str, str, int]]],
    v_cutlines: dict[str, float],
    h_cutlines: dict[str, float],
    cut_stats: dict,
    grid_size: tuple[int, int] = (6, 7),
):
    """Draw the placement grid, blocks, pins, RMST wires, and dashed global cutlines."""
    fig, ax = plt.subplots(figsize=(6.5, 7.5))
    cols, rows = grid_size

    # 1. Background grid
    ax.set_xlim(0, cols)
    ax.set_ylim(0, rows)
    ax.set_xticks(range(cols + 1))
    ax.set_yticks(range(rows + 1))
    ax.grid(True, which="both", color="#888888", linewidth=0.8, zorder=1)
    ax.set_aspect("equal")

    # 2. Blocks (a through f)
    for name, (x, y, w, h) in blocks.items():
        rect = patches.Rectangle(
            (x, y), w, h, facecolor="#f4b183", edgecolor="black", linewidth=1.1, zorder=2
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

    # 3. L-shaped Manhattan RMST wires
    elbow_styles = {("b1", "d2"): "hv", ("e1", "f2"): "hv"}
    for net_name, edges in all_edges.items():
        for u, v, _ in edges:
            x1, y1 = pin_coords[u]
            x2, y2 = pin_coords[v]
            if x1 == x2 or y1 == y2:
                ax.plot([x1, x2], [y1, y2], color="#c00000", linewidth=2.5, zorder=4)
            else:
                mode = elbow_styles.get((u, v), elbow_styles.get((v, u), "hv"))
                corner = (x2, y1) if mode == "hv" else (x1, y2)
                ax.plot(
                    [x1, corner[0], x2],
                    [y1, corner[1], y2],
                    color="#c00000",
                    linewidth=2.5,
                    zorder=4,
                )

    # 4. Dashed global vertical & horizontal cutlines with labels
    for cname, xc in v_cutlines.items():
        ax.plot([xc, xc], [-0.35, rows + 0.35], color="black",
                linestyle="--", linewidth=1.3, clip_on=False, zorder=5)
        ax.text(xc, -0.65, f"${cname[0]}_{cname[1]}$", ha="center", va="center", fontsize=12)

    for cname, yc in h_cutlines.items():
        ax.plot([-0.35, cols + 0.35], [yc, yc], color="black",
                linestyle="--", linewidth=1.3, clip_on=False, zorder=5)
        ax.text(-0.65, yc, f"${cname[0]}_{cname[1]}$", ha="center", va="center", fontsize=12)

    # 5. Pins styled by net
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
                px, py, s=75, facecolor=style["facecolor"], edgecolor=style["edgecolor"], linewidth=1.1, zorder=6
            )
            dx, dy = pin_labels[pin]
            ax.text(px + dx, py + dy, f"${pin[0]}_{pin[1]}$",
                    fontsize=12, ha="center", va="center", zorder=7)

    ax.set_title(
        f"RMST Cut Sizes: Total Crossings = {cut_stats['total_crossings']}, "
        f"$X(P) = {cut_stats['X(P)']}$, $Y(P) = {cut_stats['Y(P)']}$",
        pad=18,
        fontsize=12,
    )
    plt.tight_layout()
    plt.savefig("image.png")


if __name__ == "__main__":
    blocks = {
        "a": (0.2, 5.1, 0.8, 1.7),
        "b": (0.2, 1.2, 0.8, 1.7),
        "c": (2.1, 6.0, 1.8, 0.7),
        "d": (2.1, 3.2, 1.8, 0.7),
        "e": (3.1, 0.2, 1.8, 0.7),
        "f": (5.0, 2.2, 0.7, 2.7),
    }

    pins = {
        "a1": (1, 6), "b1": (1, 2), "d2": (3, 3),
        "c1": (3, 6), "d1": (3, 4), "f1": (5, 4),
        "e1": (4, 1), "f2": (5, 3),
    }

    pin_label_offsets = {
        "a1": (0.35, 0.25), "b1": (0.35, -0.35), "c1": (0.35, -0.35),
        "d1": (-0.35, 0.35), "d2": (-0.35, -0.35), "e1": (-0.35, 0.35),
        "f1": (-0.35, 0.35), "f2": (-0.35, -0.35),
    }

    nets = {"N1": ["a1", "b1", "d2"], "N2": ["c1", "d1", "f1"], "N3": ["e1", "f2"]}
    net_weights = {"N1": 2, "N2": 4, "N3": 1}

    # Global cutline coordinates matching the slide
    v_cutlines = {"v1": 2.0, "v2": 4.2}
    h_cutlines = {"h1": 2.5, "h2": 5.0}

    # 1. Compute RMST wirelength and edges
    lp, mst_edges = total_weighted_wirelength(nets, net_weights, pins)

    # 2. Compute cut values and congestion metrics
    stats = compute_cut_sizes(mst_edges, pins, v_cutlines, h_cutlines)

    print(f"Total Weighted Wirelength L(P) = {lp}")
    print(
        f"Vertical cuts:   psi_P(v1) = {stats['v_cuts']['v1']}, psi_P(v2) = {stats['v_cuts']['v2']}")
    print(
        f"Horizontal cuts: psi_P(h1) = {stats['h_cuts']['h1']}, psi_P(h2) = {stats['h_cuts']['h2']}")
    print(f"Total crossings = {stats['total_crossings']}")
    print(f"X(P) = {stats['X(P)']}, Y(P) = {stats['Y(P)']}")

    # 3. Plot grid with cutlines
    plot_rmst_with_cutlines(blocks, pins, pin_label_offsets, nets,
                            mst_edges, v_cutlines, h_cutlines, stats)
