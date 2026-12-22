import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

import os
os.environ["QT_QPA_PLATFORM"] = "xcb"

"""

find a linear ordering using the linear ordering algorithm

"""


def linear_ordering(blocks, nets, start_block):
    """
    finds a linear ordering of blocks to minimize net crossings and wirelength.
    """

    placed = [start_block]

    unplaced_blocks = [b for b in blocks if b != start_block]

    def evaluate_block(block, placed_set):

        new_nets = []
        terminating_nets = []
        continuing_nets = []

        for net, blocks_connected_to_net in nets.items():

            # si el bloque no esta conectado skip it

            # solo quieres las nets que conectan al bloque de alguna manera

            if block not in blocks_connected_to_net:
                continue

            # aqui ya sabemos que el bloque esta en el set del net
            # block no es un set lo tienes que convertir en un set

            other_blocks = blocks_connected_to_net - {block}

            if other_blocks.isdisjoint(placed_set):

                new_nets.append(net)

            elif other_blocks.issubset(placed_set):

                terminating_nets.append(net)

            else:

                continuing_nets.append(net)

        gain = len(terminating_nets) - len(new_nets)

        return gain, new_nets, terminating_nets, continuing_nets

    gain, new_nets, terminating_nets, continuing_nets = evaluate_block(start_block, set())

    # every net touching a is classified as new net
    # print(
    #     f"Nets for {start_block} in set {set()}\nGain: {gain} New nets: {new_nets} Terminating nets {terminating_nets} Continuing nets {continuing_nets}"
    # )

    while unplaced_blocks:

        placed_set = set(placed)

        candidates = []

        for block in unplaced_blocks:

            gain, new_nets, terminating_nets, continuing_nets = evaluate_block(block, placed_set)

            candidates.append((gain, len(continuing_nets), block,
                              new_nets, terminating_nets, continuing_nets))

        # escoge los que tienen el max gain o en caso de empate el max len de continuing nets y despues escoge el que sea mas cerca a a.

        # print(ord(x[2]))

        def sort_function(candidate):

            gain, len_continuing_nets, block_name, *_ = candidate

            # print(gain, len_continuing_nets, -ord(block_name))

            return (gain, len_continuing_nets, -ord(block_name))

        best = max(candidates, key=sort_function)

        chosen_block = best[2]

        placed.append(chosen_block)

        unplaced_blocks.remove(chosen_block)

    # print(placed)

    return placed


def draw_linear_netlist_clean(
    order: list[str],
    nets: dict[str, set[str]],
    image_file_name: str,
    title: str = "Ordered Netlist Routing Diagram (Separated Pins & Wire Jumps)",
):
    """Draws a 1D linear placement schematic with distinct pin offsets,

    non-overlapping tracks, and semicircular wire-jump bridges at crossings.
    """
    pos = {block: idx for idx, block in enumerate(order)}

    # 1. Assign distinct horizontal pin slots across each block's top edge
    pin_x_map: dict[tuple[str, str], float] = {}
    for block in order:
        connected_nets = sorted(
            [n_name for n_name, b_set in nets.items() if block in b_set]
        )
        count = len(connected_nets)
        # Spread pins evenly across [-0.22, +0.22] around block center
        offsets = np.linspace(-0.20, 0.20, count) if count > 1 else [0.0]
        for net_name, offset in zip(connected_nets, offsets):
            pin_x_map[(net_name, block)] = pos[block] + float(offset)

    # 2. Build net intervals using exact pin x-coordinates
    net_spans = []
    for net_name, net_blocks in nets.items():
        sorted_blocks = sorted(net_blocks, key=lambda b: pos[b])
        xs = [pin_x_map[(net_name, b)] for b in sorted_blocks]
        block_span = pos[sorted_blocks[-1]] - pos[sorted_blocks[0]]
        net_spans.append({
            "name": net_name,
            "start": xs[0],
            "end": xs[-1],
            "pins": xs,
            "span": block_span,
        })

    # Sort by start coordinate, then shorter span first (Left-Edge Algorithm)
    net_spans.sort(key=lambda n: (n["start"], n["span"], n["name"]))

    # 3. Assign non-overlapping horizontal tracks (with a small clearance margin)
    tracks: list[list[dict]] = []
    clearance = 0.08
    for net in net_spans:
        placed = False
        for track_idx, track in enumerate(tracks):
            if all(
                net["end"] + clearance < existing["start"]
                or net["start"] - clearance > existing["end"]
                for existing in track
            ):
                net["track"] = track_idx + 1
                track.append(net)
                placed = True
                break
        if not placed:
            net["track"] = len(tracks) + 1
            tracks.append([net])

    # 4. Set up Matplotlib canvas
    fig, ax = plt.subplots(figsize=(11, 6.2))
    colors = plt.cm.tab10.colors
    block_w, block_h = 0.62, 0.55
    block_y = 0.0
    track_spacing = 0.90
    base_y = 0.55

    # Draw blocks along the bottom row
    for idx, block in enumerate(order):
        rect = patches.FancyBboxPatch(
            (idx - block_w / 2, block_y - block_h / 2),
            block_w,
            block_h,
            boxstyle="round,pad=0.04,rounding_size=0.08",
            facecolor="#1E293B",
            edgecolor="#0F172A",
            linewidth=2,
            zorder=4,
        )
        ax.add_patch(rect)
        ax.text(
            idx,
            block_y,
            block.upper(),
            color="white",
            fontsize=13,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=5,
        )

    # Draw dashed channel cut lines between blocks
    for cut_x in [i + 0.5 for i in range(len(order) - 1)]:
        ax.axvline(
            cut_x,
            color="#CBD5E1",
            linestyle="--",
            linewidth=1,
            ymin=0.08,
            ymax=0.92,
            zorder=1,
        )

    # 5. Draw nets with wire-jump bridges wherever a vertical drop crosses a trunk
    jump_radius = 0.075
    for idx, net in enumerate(net_spans):
        color = colors[idx % len(colors)]
        y_track = net["track"] * track_spacing + base_y

        # Horizontal trunk
        ax.plot(
            [net["start"], net["end"]],
            [y_track, y_track],
            color=color,
            linewidth=2.8,
            solid_capstyle="round",
            label=f"{net['name']} (span={net['span']})",
            zorder=3,
        )

        # Net label centered above trunk
        mid_x = (net["start"] + net["end"]) / 2
        ax.text(
            mid_x,
            y_track + 0.13,
            net["name"],
            color=color,
            fontsize=10,
            fontweight="bold",
            ha="center",
            va="bottom",
            zorder=7,
        )

        # Vertical pin drops with semicircular bridges over lower horizontal trunks
        for px in net["pins"]:
            y_bottom = block_y + block_h / 2
            # Find any lower horizontal trunks that this vertical drop crosses
            crossed_ys = sorted([
                other["track"] * track_spacing + base_y
                for other in net_spans
                if other["name"] != net["name"]
                and other["track"] < net["track"]
                and other["start"] < px < other["end"]
            ])

            current_y = y_bottom
            for cy in crossed_ys:
                # Straight vertical segment up to bottom of jump arc
                ax.plot(
                    [px, px],
                    [current_y, cy - jump_radius],
                    color=color,
                    linewidth=2.0,
                    zorder=2,
                )
                # Semicircular wire-jump bridge to the right
                arc = patches.Arc(
                    (px, cy),
                    width=jump_radius * 2,
                    height=jump_radius * 2,
                    angle=0,
                    theta1=-90,
                    theta2=90,
                    color=color,
                    linewidth=2.0,
                    zorder=6,
                )
                ax.add_patch(arc)
                current_y = cy + jump_radius

            # Final vertical segment into the net's own track
            ax.plot(
                [px, px],
                [current_y, y_track],
                color=color,
                linewidth=2.0,
                zorder=2,
            )

            # Track solder dot & block pin terminal dot
            ax.scatter([px], [y_track], color=color, s=45, zorder=5)
            ax.scatter([px], [y_bottom], color="#38BDF8", edgecolor="#0F172A", s=40, zorder=6)

    # 6. Formatting, legend, and metrics
    total_span = sum(n["span"] for n in net_spans)
    max_density = len(tracks)
    ax.set_title(
        f"{title}\nOrder: <{', '.join(order)}>  |  Total Net Span: {total_span}  |"
        f"  Channel Density: {max_density} tracks",
        fontsize=12,
        fontweight="bold",
        pad=14,
    )

    ax.set_xlim(-0.6, len(order) - 0.4)
    ax.set_ylim(-0.6, max_density * track_spacing + base_y + 0.7)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([f"Pos {i}" for i in range(len(order))], fontsize=10)
    ax.set_yticks([t * track_spacing + base_y for t in range(1, max_density + 1)])
    ax.set_yticklabels(
        [f"Track {t}" for t in range(1, max_density + 1)], fontsize=10
    )

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.01, 1.0),
        title="Nets & Spans",
        frameon=True,
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94A3B8")
    ax.spines["bottom"].set_color("#94A3B8")

    plt.tight_layout()
    plt.savefig(image_file_name)
