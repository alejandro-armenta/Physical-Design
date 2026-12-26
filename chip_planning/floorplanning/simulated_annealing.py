from __future__ import annotations

import matplotlib.pyplot as plt

import matplotlib.patches as patches

import math

import random

from chip_planning.floorplanning.floorplan2sequence import floorplan2sequence
from chip_planning.floorplanning.sequence2floorplan import sequence2floorplan


def placed_to_sequence_pair(placed, image_name):
    """
    converts an existing non overlapping dict {block: (x,y,w,h)}
    into a sequence pair splus, sminus
    """

    a = floorplan2sequence()

    graph_plus, graph_minus = a.get_sequence(placed, image_name)

    return graph_plus, graph_minus


def pack_sequence_pair(splus, sminus, orientations):

    a = sequence2floorplan()

    packed_blocks, total_w, total_h, total_area = a.pack_sequence_pairs(splus, sminus, orientations)

    return packed_blocks, total_w, total_h, total_area


def compute_hpwl(placed, nets):
    """
    computes half perimeter wirelength using block centers.

    estimates the wirelength of each net

    find the pin coordinates block centers
    """

    hpwl_total = 0.0

    for net, blocks_for_net in nets.items():

        xs = []
        ys = []

        for b in blocks_for_net:
            # x, y, w, h

            x0, y0, w, h = placed[b]

            xcenter = x0 + (w / 2.0)
            ycenter = y0 + (h / 2.0)

            xs.append(xcenter)
            ys.append(ycenter)

        bbox_width = max(xs) - min(xs)

        bbox_height = max(ys) - min(ys)

        hpwl = bbox_width + bbox_height

        hpwl_total += hpwl

    # print(hpwl_total)

    return hpwl_total


def evaluate_cost(placed, area, nets, alpha, beta):

    hpwl = compute_hpwl(placed, nets)

    # que tan largo son los cables y que tan grande es el area del chip
    cost = alpha * area + beta * hpwl

    return cost, hpwl


def swap_plus(new_sp):
    """
    sp es una lista de bloques ordenados
    """

    if len(new_sp) >= 2:

        choices = random.sample(range(len(new_sp)), 2)

        i, j = choices

        new_sp[i], new_sp[j] = new_sp[j], new_sp[i]

    else:

        raise ValueError("new_sp must be length 2 or more to swap.")


def swap_minus(new_sm):

    if len(new_sm) >= 2:

        choices = random.sample(range(len(new_sm)), 2)

        i, j = choices

        new_sm[i], new_sm[j] = new_sm[j], new_sm[i]

    else:
        raise ValueError("new_sm must be length 2 or more to swap.")


def swap_both(new_sp, new_sm):

    if len(new_sp) >= 2 and len(new_sm) >= 2:

        choices = random.sample(range(len(new_sp)), 2)

        i, j = choices

        # here you gatter de original

        a = new_sp[i]

        b = new_sp[j]

        # swap

        new_sp[i] = b

        new_sp[j] = a

        # estos indices son diferentes de los indices de arriba

        idxa = new_sm.index(a)

        idxb = new_sm.index(b)

        new_sm[idxa] = b

        new_sm[idxb] = a

    else:
        raise ValueError("new_sp must be length 2 or more to swap.")


def rotate(block_dimensions, new_orient):
    # buscas en todas los bloques posibles bloques rotables si no hayas ninguno no haces nada

    # print([block for block, list_of_possible_configurations in block_dimensions.items()
    #    if len(list_of_possible_configurations) > 1])

    list_of_blocks_rotable = [block for block, list_of_possible_configurations in block_dimensions.items(
    ) if len(list_of_possible_configurations) > 1]

    if list_of_blocks_rotable:

        # escoges uno de los que se pueden rotar y lo rotas

        a = random.choice(list_of_blocks_rotable)

        current = new_orient[a]

        # esta es la corriente no la puedes escoger otra vez tienes que escoger otra al azar.

        list_of_possible_configurations = block_dimensions[a]

        # list_of_possible_configurations

        b = [o for o in list_of_possible_configurations if o != current]

        new_choice = random.choice(b)

        new_orient[a] = new_choice


def perturb_sequence_pair(s_plus, s_minus, orientations, block_dimensions):
    """
    swap two blocks in s+ only
    swap two blocks in s- only
    """

    new_sp = s_plus.copy()
    new_sm = s_minus.copy()

    new_orient = orientations.copy()

    move = random.choice(["swap_plus", "swap_minus", "swap_both", "rotate"])

    match move:

        case "swap_plus":

            swap_plus(new_sp)

        case "swap_minus":

            swap_minus(new_sm)

        case "swap_both":

            swap_both(new_sp, new_sm)

        case "rotate":

            rotate(block_dimensions, new_orient)

    return new_sp, new_sm, new_orient


class sa_state():

    def __init__(self, sp, sm, orient, placed, bw, bh, area, hpwl, cost):

        self.state = {
            "s_plus": sp.copy(),
            "s_minus": sm.copy(),
            "orientations": orient.copy(),
            "placed": placed.copy(),
            "bw": bw,
            "bh": bh,
            "area": area,
            "hpwl": hpwl,
            "cost": cost
        }

    def get_best_state(self):
        return self.state

    def __getitem__(self, key: str):
        return self.state[key]

    def __setitem__(self, key: str, value):
        self.state[key] = value

    @classmethod
    def from_sequence_pair(cls, sp, sm, orient, nets, alpha, beta):

        placed, bw, bh, area = pack_sequence_pair(
            sp,
            sm,
            orient
        )

        cost, hpwl = evaluate_cost(
            placed,
            area,
            nets,
            alpha,
            beta
        )

        return cls(
            sp,
            sm,
            orient,
            placed,
            bw,
            bh,
            area,
            hpwl,
            cost
        )

    @classmethod
    def from_other_sa_state(cls, other: sa_state) -> sa_state:

        s = other.state

        return cls(
            s["s_plus"],
            s["s_minus"],
            s["orientations"],
            s["placed"],
            s["bw"],
            s["bh"],
            s["area"],
            s["hpwl"],
            s["cost"]
        )


def simulated_annealing_sp(
        history,
        block_dimensions,
        nets,
        initial_temp=80.0,
        final_temp=0.05,
        cooling_rate=0.94,
        moves_per_temperature=30,
        alpha=0.7,
        beta=0.3,
        seed=42
):

    random.seed(seed)

    init = history[-1][1]

    init_sp, init_sm = placed_to_sequence_pair(init, "first.png")

    init_orient = {block: (w, h) for block, (x, y, w, h) in init.items()}

    # este es un constructor
    curr_state = sa_state.from_sequence_pair(init_sp, init_sm, init_orient, nets, alpha, beta)

    best_state = sa_state.from_other_sa_state(curr_state)

    cost_trace = [curr_state["cost"]]
    best_trace = [best_state["cost"]]

    temp = initial_temp

    while temp > final_temp:

        for _ in range(moves_per_temperature):

            cand_sp, cand_sm, cand_orient = perturb_sequence_pair(
                curr_state["s_plus"],
                curr_state["s_minus"],
                curr_state["orientations"],
                block_dimensions
            )

            # esta madre es un constructor
            cand_state = sa_state.from_sequence_pair(
                cand_sp,
                cand_sm,
                cand_orient,
                nets,
                alpha,
                beta
            )

            delta = cand_state["cost"] - curr_state["cost"]

            if delta <= 0 or random.random() < math.exp(-delta/temp):

                # y aqui no
                curr_state = cand_state

                if curr_state['cost'] < best_state["cost"]:
                    # digamos que aqui se hace un deep copy
                    best_state = sa_state.from_other_sa_state(curr_state)

            cost_trace.append(curr_state["cost"])
            best_trace.append(best_state['cost'])

        temp *= cooling_rate

    return best_state.get_best_state(), cost_trace, best_trace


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
