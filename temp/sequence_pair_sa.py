import math
import random
from functools import cmp_to_key
import matplotlib.pyplot as plt
import matplotlib.patches as patches


def placed_to_sequence_pair(placed):
    """
    Converts an existing non-overlapping placement dict {block: (x, y, w, h)}
    into a valid Sequence Pair (s_plus, s_minus) for warm-starting SA.
    """
    blocks = list(placed.keys())

    def is_left_of(a, b):
        xa, _, wa, _ = placed[a]
        xb, _, _, _ = placed[b]
        return (xa + wa) <= xb

    def is_below(a, b):
        _, ya, _, ha = placed[a]
        _, yb, _, _ = placed[b]
        return (ya + ha) <= yb

    # In S+: a before b if a is LEFT of b OR a is ABOVE b
    def cmp_s_plus(a, b):
        if a == b:
            return 0
        if is_left_of(a, b) or is_below(b, a):
            return -1
        if is_left_of(b, a) or is_below(a, b):
            return 1
        return -1 if a < b else 1

    # In S-: a before b if a is LEFT of b OR a is BELOW b
    def cmp_s_minus(a, b):
        if a == b:
            return 0
        if is_left_of(a, b) or is_below(a, b):
            return -1
        if is_left_of(b, a) or is_below(b, a):
            return 1
        return -1 if a < b else 1

    s_plus = sorted(blocks, key=cmp_to_key(cmp_s_plus))
    s_minus = sorted(blocks, key=cmp_to_key(cmp_s_minus))
    return s_plus, s_minus


def _weighted_lcs(seq_a, seq_b, weights):
    """
    Tang & Wong O(N^2) Longest Common Subsequence packing pass.
    Returns starting coordinates for each block and total span.
    """
    pos_b = {block: idx for idx, block in enumerate(seq_b)}
    n = len(seq_a)
    length = [0] * n
    coords = {}

    for block in seq_a:
        p = pos_b[block]
        # Start coordinate is the max prefix length before index p in seq_b
        x_start = max(length[:p], default=0)
        coords[block] = x_start
        span_end = x_start + weights[block]
        for j in range(p, n):
            if span_end > length[j]:
                length[j] = span_end

    total_span = max(length, default=0)
    return coords, total_span


def pack_sequence_pair(s_plus, s_minus, orientations):
    """
    Decodes (s_plus, s_minus) and orientations {block: (w, h)} into
    compact non-overlapping coordinates {block: (x, y, w, h)}.
    """
    widths = {b: orientations[b][0] for b in s_plus}
    heights = {b: orientations[b][1] for b in s_plus}

    # X-coordinates: LCS on (S+, S-)
    xs, bw = _weighted_lcs(s_plus, s_minus, widths)

    # Y-coordinates: LCS on (reversed(S+), S-)
    ys, bh = _weighted_lcs(list(reversed(s_plus)), s_minus, heights)

    placed = {
        b: (xs[b], ys[b], widths[b], heights[b])
        for b in s_plus
    }
    area = bw * bh
    return placed, bw, bh, area


def compute_hpwl(placed, nets):
    """Computes Half-Perimeter Wirelength (HPWL) using block centers."""
    total_hpwl = 0.0
    for net_blocks in nets.values():
        xs = [placed[b][0] + placed[b][2] / 2.0 for b in net_blocks]
        ys = [placed[b][1] + placed[b][3] / 2.0 for b in net_blocks]
        total_hpwl += (max(xs) - min(xs)) + (max(ys) - min(ys))
    return total_hpwl


def evaluate_cost(placed, bw, bh, area, nets, alpha=0.7, beta=0.3):
    hpwl = compute_hpwl(placed, nets)
    cost = alpha * area + beta * hpwl
    return cost, hpwl


def perturb_sequence_pair(s_plus, s_minus, orientations, block_dimensions):
    """
    Standard Sequence Pair SA move set:
      1. Swap two blocks in S+ only
      2. Swap two blocks in S- only
      3. Swap two blocks in both S+ and S- simultaneously
      4. Rotate / change orientation of a block
    """
    new_sp = s_plus.copy()
    new_sm = s_minus.copy()
    new_orient = orientations.copy()

    move = random.choice(["swap_plus", "swap_minus", "swap_both", "rotate"])

    if move == "swap_plus" and len(new_sp) >= 2:
        i, j = random.sample(range(len(new_sp)), 2)
        new_sp[i], new_sp[j] = new_sp[j], new_sp[i]

    elif move == "swap_minus" and len(new_sm) >= 2:
        i, j = random.sample(range(len(new_sm)), 2)
        new_sm[i], new_sm[j] = new_sm[j], new_sm[i]

    elif move == "swap_both" and len(new_sp) >= 2:
        i, j = random.sample(range(len(new_sp)), 2)
        b1, b2 = new_sp[i], new_sp[j]
        new_sp[i], new_sp[j] = b2, b1
        idx1, idx2 = new_sm.index(b1), new_sm.index(b2)
        new_sm[idx1], new_sm[idx2] = b2, b1

    else:
        rotatable = [b for b, opts in block_dimensions.items() if len(opts) > 1]
        if rotatable:
            target = random.choice(rotatable)
            current = new_orient[target]
            alternatives = [o for o in block_dimensions[target] if o != current]
            new_orient[target] = random.choice(alternatives)

    return new_sp, new_sm, new_orient


def simulated_annealing_sp(
    initial_history,
    block_dimensions,
    nets,
    initial_temp=80.0,
    final_temp=0.05,
    cooling_rate=0.94,
    moves_per_temp=30,
    alpha=0.7,
    beta=0.3,
    seed=42,
):
    """Runs Sequence Pair Simulated Annealing starting from cluster_growth_2d output."""
    random.seed(seed)

    # Extract initial placement and encode as Sequence Pair
    _, init_placed, _, _, _ = initial_history[-1]
    curr_sp, curr_sm = placed_to_sequence_pair(init_placed)
    curr_orient = {b: (w, h) for b, (_, _, w, h) in init_placed.items()}

    curr_placed, curr_bw, curr_bh, curr_area = pack_sequence_pair(
        curr_sp, curr_sm, curr_orient
    )
    curr_cost, curr_hpwl = evaluate_cost(
        curr_placed, curr_bw, curr_bh, curr_area, nets, alpha, beta
    )

    best_state = {
        "s_plus": curr_sp.copy(),
        "s_minus": curr_sm.copy(),
        "orientations": curr_orient.copy(),
        "placed": curr_placed.copy(),
        "bw": curr_bw,
        "bh": curr_bh,
        "area": curr_area,
        "hpwl": curr_hpwl,
        "cost": curr_cost,
    }

    cost_trace = [curr_cost]
    best_trace = [curr_cost]

    temp = initial_temp
    while temp > final_temp:
        for _ in range(moves_per_temp):
            cand_sp, cand_sm, cand_orient = perturb_sequence_pair(
                curr_sp, curr_sm, curr_orient, block_dimensions
            )
            cand_placed, cand_bw, cand_bh, cand_area = pack_sequence_pair(
                cand_sp, cand_sm, cand_orient
            )
            cand_cost, cand_hpwl = evaluate_cost(
                cand_placed, cand_bw, cand_bh, cand_area, nets, alpha, beta
            )

            delta = cand_cost - curr_cost
            if delta <= 0 or random.random() < math.exp(-delta / temp):
                curr_sp, curr_sm, curr_orient = cand_sp, cand_sm, cand_orient
                curr_placed, curr_bw, curr_bh, curr_area = (
                    cand_placed, cand_bw, cand_bh, cand_area
                )
                curr_cost, curr_hpwl = cand_cost, cand_hpwl

                if curr_cost < best_state["cost"]:
                    best_state = {
                        "s_plus": curr_sp.copy(),
                        "s_minus": curr_sm.copy(),
                        "orientations": curr_orient.copy(),
                        "placed": curr_placed.copy(),
                        "bw": curr_bw,
                        "bh": curr_bh,
                        "area": curr_area,
                        "hpwl": curr_hpwl,
                        "cost": curr_cost,
                    }

            cost_trace.append(curr_cost)
            best_trace.append(best_state["cost"])

        temp *= cooling_rate

    return best_state, cost_trace, best_trace


def _draw_net_flylines(ax, placed, nets):
    """Draws color-coded net flylines (star topology to net center) and terminal dots."""
    colors = plt.cm.tab10.colors

    # Plot block center terminal markers
    for x, y, w, h in placed.values():
        ax.scatter(
            [x + w / 2.0], [y + h / 2.0],
            color="#0F172A", s=24, zorder=6
        )

    for idx, (net_name, net_blocks) in enumerate(sorted(nets.items())):
        color = colors[idx % len(colors)]
        pts = [
            (placed[b][0] + placed[b][2] / 2.0, placed[b][1] + placed[b][3] / 2.0)
            for b in net_blocks
        ]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]

        if len(pts) == 2:
            # 2-pin net: direct segment
            ax.plot(
                xs, ys, color=color, linewidth=1.8, alpha=0.85,
                label=net_name, zorder=5
            )
        else:
            # Multi-pin net: star connection to the net's bounding-box midpoint
            cx = (min(xs) + max(xs)) / 2.0
            cy = (min(ys) + max(ys)) / 2.0
            for i, (px, py) in enumerate(pts):
                ax.plot(
                    [px, cx], [py, cy], color=color, linewidth=1.8, alpha=0.85,
                    label=net_name if i == 0 else None, zorder=5
                )
            ax.scatter([cx], [cy], color=color, s=28, marker="D", zorder=6)


def plot_sp_sa_results(initial_history, best_state, nets, cost_trace, best_trace):
    """Plots Initial Cluster Growth vs. Sequence Pair SA floorplan with net flylines."""
    _, init_placed, init_bw, init_bh, init_area = initial_history[-1]
    init_hpwl = compute_hpwl(init_placed, nets)

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.0))
    lim_w = max(init_bw, best_state["bw"]) + 1
    lim_h = max(init_bh, best_state["bh"]) + 1

    panels = [
        (
            axes[0],
            init_placed,
            init_bw,
            init_bh,
            f"Initial Cluster Growth\nBox: {init_bw}×{init_bh} (Area={init_area}, HPWL={init_hpwl:.1f})",
        ),
        (
            axes[1],
            best_state["placed"],
            best_state["bw"],
            best_state["bh"],
            f"Sequence Pair SA\nS+={''.join(best_state['s_plus'])}, S-={''.join(best_state['s_minus'])}\n"
            f"Box: {best_state['bw']}×{best_state['bh']} (Area={best_state['area']}, HPWL={best_state['hpwl']:.1f})",
        ),
    ]

    for ax, placed, bw, bh, title in panels:
        bbox = patches.Rectangle(
            (0, 0), bw, bh, linewidth=2.2, edgecolor="crimson", facecolor="none", zorder=4
        )
        ax.add_patch(bbox)

        for name, (x, y, w, h) in placed.items():
            rect = patches.Rectangle(
                (x, y), w, h, linewidth=1.2, edgecolor="#1a2530",
                facecolor="#cfe2f3", alpha=0.85, zorder=2
            )
            ax.add_patch(rect)
            ax.text(
                x + w / 2.0,
                y + h / 2.0 + 0.18,
                f"{name} ({w}×{h})",
                ha="center",
                va="bottom",
                color="#111111",
                fontweight="bold",
                fontsize=8.5,
                zorder=7,
            )

        _draw_net_flylines(ax, placed, nets)

        ax.set_xlim(0, lim_w)
        ax.set_ylim(0, lim_h)
        ax.set_xticks(range(0, lim_w + 1))
        ax.set_yticks(range(0, lim_h + 1))
        ax.set_aspect("equal")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.set_xlabel("Width (w)")
        ax.set_ylabel("Height (h)")
        ax.set_title(title, fontsize=10)

    # Shared net legend placed neatly on the middle panel
    axes[1].legend(
        loc="upper right",
        fontsize=8,
        framealpha=0.9,
        title="Nets",
        title_fontsize=8.5,
    )

    axes[2].plot(cost_trace, color="#94A3B8", alpha=0.6, linewidth=1, label="Current Cost")
    axes[2].plot(best_trace, color="#DC2626", linewidth=2, label="Best Cost")
    axes[2].set_title("Sequence Pair SA Convergence", fontsize=10.5)
    axes[2].set_xlabel("Iteration")
    axes[2].set_ylabel("Weighted Cost")
    axes[2].grid(True, linestyle=":", alpha=0.6)
    axes[2].legend()

    plt.tight_layout()
    plt.savefig("sp_sa_floorplan.png")
