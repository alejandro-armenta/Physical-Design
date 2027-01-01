from fractions import Fraction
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
        total_lp += weights[net_name] * rmst_len
        all_edges[net_name] = edges

    return total_lp, all_edges


def get_routed_segments(
    all_edges: dict[str, list[tuple[str, str, int]]],
    pin_coords: dict[str, tuple[int, int]],
    elbow_styles: dict[tuple[str, str], str],
) -> dict[str, list[tuple[tuple[float, float], tuple[float, float]]]]:
    """
    Convert each RMST edge into explicit horizontal and vertical line segments
    based on its chosen L-shape bend ('hv' = horizontal first, 'vh' = vertical first).
    """
    routed_segments = {}

    for net_name, edges in all_edges.items():
        segs = []
        for u, v, _ in edges:
            p1 = pin_coords[u]
            p2 = pin_coords[v]
            if p1[0] == p2[0] or p1[1] == p2[1]:
                segs.append((p1, p2))
            else:
                mode = elbow_styles.get((u, v), elbow_styles.get((v, u), "hv"))
                corner = (p2[0], p1[1]) if mode == "hv" else (p1[0], p2[1])
                segs.append((p1, corner))
                segs.append((corner, p2))
        routed_segments[net_name] = segs

    return routed_segments


def compute_wire_density(
    routed_segments: dict[str, list[tuple[tuple[float, float], tuple[float, float]]]],
    local_h_cuts: dict[str, tuple[float, tuple[float, float]]],
    local_v_cuts: dict[str, tuple[float, tuple[float, float]]],
    capacity: int = 3,
) -> dict:
    """
    Compute local cutline demand eta_P(e), maximum demand, wire density Phi(P),
    and routability (Phi(P) <= 1).
    """
    eta_h = {name: 0 for name in local_h_cuts}
    eta_v = {name: 0 for name in local_v_cuts}

    for net_name, segs in routed_segments.items():
        for (x1, y1), (x2, y2) in segs:
            # Vertical wire segment (x1 == x2) -> checks horizontal local cutlines
            if x1 == x2:
                min_y, max_y = min(y1, y2), max(y1, y2)
                for cname, (yc, (xs, xe)) in local_h_cuts.items():
                    if xs <= x1 <= xe and min_y < yc < max_y:
                        eta_h[cname] += 1

            # Horizontal wire segment (y1 == y2) -> checks vertical local cutlines
            elif y1 == y2:
                min_x, max_x = min(x1, x2), max(x1, x2)
                for cname, (xc, (ys, ye)) in local_v_cuts.items():
                    if ys <= y1 <= ye and min_x < xc < max_x:
                        eta_v[cname] += 1

    all_demands = list(eta_h.values()) + list(eta_v.values())
    max_eta = max(all_demands) if all_demands else 0
    phi_frac = Fraction(max_eta, capacity)
    is_routable = phi_frac <= 1

    return {
        "eta_h": eta_h,
        "eta_v": eta_v,
        "max_eta": max_eta,
        "capacity": capacity,
        "phi_frac": phi_frac,
        "phi_float": float(phi_frac),
        "is_routable": is_routable,
    }


def plot_wire_density_grid(
    blocks: dict[str, tuple[float, float, float, float]],
    pin_coords: dict[str, tuple[int, int]],
    pin_labels: dict[str, tuple[float, float]],
    nets: dict[str, list[str]],
    routed_segments: dict[str, list[tuple[tuple[float, float], tuple[float, float]]]],
    local_h_cuts: dict[str, tuple[float, tuple[float, float]]],
    local_v_cuts: dict[str, tuple[float, tuple[float, float]]],
    density_stats: dict,
    grid_size: tuple[int, int] = (6, 7),
):
    """Plot the placement grid, routed RMST segments, and 12 local cutlines with clean label spacing."""
    fig, ax = plt.subplots(figsize=(6.8, 7.6))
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

    # 3. Routed RMST segments
    for net_name, segs in routed_segments.items():
        for (x1, y1), (x2, y2) in segs:
            ax.plot([x1, x2], [y1, y2], color="#c00000", linewidth=2.5, zorder=4)

    # 4. Local horizontal & vertical cutlines (h1-h6, v1-v6) with non-overlapping label positions
    h_label_offsets = {
        "h1": (-0.45, 0.0),
        "h2": (0.45, -0.32),   # Clean open space left of the (3,2) red corner
        "h3": (2.25, 0.0),
        "h4": (-0.45, 0.0),
        "h5": (0.45, 0.32),    # Clean open space left of the vertical wire at x=3
        "h6": (2.25, 0.0),
    }
    for cname, (yc, (xs, xe)) in local_h_cuts.items():
        ax.plot([xs, xe], [yc, yc], color="black", linestyle="--",
                linewidth=1.3, clip_on=False, zorder=5)
        dx, dy = h_label_offsets[cname]
        ax.text(xs + dx, yc + dy, f"${cname[0]}_{cname[1]}$",
                ha="center", va="center", fontsize=11, zorder=7)

    v_label_offsets = {
        "v1": (0.0, -0.55),
        "v2": (-0.45, 1.25),
        "v3": (-0.45, 1.50),   # Placed inside grid along v3 so it never touches the title
        "v4": (0.0, -0.55),
        "v5": (0.45, 1.25),
        "v6": (0.45, 1.50),    # Placed inside grid along v6 so it never touches the title
    }
    for cname, (xc, (ys, ye)) in local_v_cuts.items():
        ax.plot([xc, xc], [ys, ye], color="black", linestyle="--",
                linewidth=1.3, clip_on=False, zorder=5)
        dx, dy = v_label_offsets[cname]
        ax.text(xc + dx, ys + dy, f"${cname[0]}_{cname[1]}$",
                ha="center", va="center", fontsize=11, zorder=7)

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
                    fontsize=11, ha="center", va="center", zorder=7)

    status = "Routable" if density_stats["is_routable"] else "Unroutable"
    ax.set_title(
        f"Wire Density $\\Phi(P) = {density_stats['phi_frac']}$ "
        f"(Max $\\eta_P(e) = {density_stats['max_eta']}$, $\\sigma_P = {density_stats['capacity']}$) — {status}",
        pad=26,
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

    # Updated e1 offset to (-0.35, 0.35) so it avoids dashed cutline v4 at x = 4.2
    pin_label_offsets = {
        "a1": (0.35, 0.25), "b1": (0.35, -0.35), "c1": (0.35, -0.35),
        "d1": (-0.35, 0.35), "d2": (-0.35, -0.35), "e1": (-0.35, 0.35),
        "f1": (-0.35, 0.35), "f2": (-0.35, -0.35),
    }

    nets = {"N1": ["a1", "b1", "d2"], "N2": ["c1", "d1", "f1"], "N3": ["e1", "f2"]}
    net_weights = {"N1": 2, "N2": 4, "N3": 1}

    elbow_styles = {("b1", "d2"): "hv", ("e1", "f2"): "vh"}

    local_h_cuts = {
        "h1": (2.5, (-0.2, 2.0)),
        "h2": (2.5, (2.0, 4.2)),
        "h3": (2.5, (4.2, 6.2)),
        "h4": (5.0, (-0.2, 2.0)),
        "h5": (5.0, (2.0, 4.2)),
        "h6": (5.0, (4.2, 6.2)),
    }
    local_v_cuts = {
        "v1": (2.0, (-0.2, 2.5)),
        "v2": (2.0, (2.5, 5.0)),
        "v3": (2.0, (5.0, 7.2)),
        "v4": (4.2, (-0.2, 2.5)),
        "v5": (4.2, (2.5, 5.0)),
        "v6": (4.2, (5.0, 7.2)),
    }

    lp, mst_edges = total_weighted_wirelength(nets, net_weights, pins)
    routed_segs = get_routed_segments(mst_edges, pins, elbow_styles)

    density = compute_wire_density(routed_segs, local_h_cuts, local_v_cuts, capacity=3)

    print("Horizontal edges:")
    for k, v in density["eta_h"].items():
        print(f"  eta_P({k}) = {v}")

    print("\nVertical edges:")
    for k, v in density["eta_v"].items():
        print(f"  eta_P({k}) = {v}")

    print(f"\nMaximum eta_P(e) = {density['max_eta']}")
    print(f"Phi(P) = {density['phi_frac']} ({density['phi_float']:.2f})")
    print(f"Routable (Phi(P) <= 1): {density['is_routable']}")

    plot_wire_density_grid(
        blocks, pins, pin_label_offsets, nets, routed_segs, local_h_cuts, local_v_cuts, density
    )
