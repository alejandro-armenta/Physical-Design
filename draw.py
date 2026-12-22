import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np


def draw_linear_netlist_with_cuts(
    order: list[str],
    nets: dict[str, set[str]],
    title: str = "Ordered Netlist Routing Diagram (with Cut-Density Annotations)",
):
    """Draws a 1D linear placement schematic with separated pins, wire jumps,

    and cut-density badges above each vertical channel cut line.
    """
    pos = {block: idx for idx, block in enumerate(order)}

    # 1. Assign distinct horizontal pin slots across each block's top edge
    pin_x_map: dict[tuple[str, str], float] = {}
    for block in order:
        connected_nets = sorted(
            [n_name for n_name, b_set in nets.items() if block in b_set]
        )
        count = len(connected_nets)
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

    # 3. Assign non-overlapping horizontal tracks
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
    fig, ax = plt.subplots(figsize=(11, 6.5))
    colors = plt.cm.tab10.colors
    block_w, block_h = 0.62, 0.55
    block_y = 0.0
    track_spacing = 0.90
    base_y = 0.55
    max_tracks = len(tracks)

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

    # 5. Draw vertical dashed cut lines and cut-density annotations
    cut_positions = [i + 0.5 for i in range(len(order) - 1)]
    cut_counts = [
        sum(1 for net in net_spans if net["start"] < cut_x < net["end"])
        for cut_x in cut_positions
    ]
    max_cut = max(cut_counts) if cut_counts else 0
    top_y = max_tracks * track_spacing + base_y + 0.55

    for cut_x, count in zip(cut_positions, cut_counts):
        is_bottleneck = count == max_cut and max_cut > 0
        line_color = "#EF4444" if is_bottleneck else "#CBD5E1"
        badge_bg = "#FEE2E2" if is_bottleneck else "#F1F5F9"
        badge_edge = "#EF4444" if is_bottleneck else "#94A3B8"
        text_color = "#B91C1C" if is_bottleneck else "#334155"

        ax.plot(
            [cut_x, cut_x],
            [block_y - 0.15, top_y - 0.12],
            color=line_color,
            linestyle="--",
            linewidth=1.4 if is_bottleneck else 1.0,
            zorder=1,
        )

        ax.text(
            cut_x,
            top_y,
            f"Cut: {count}",
            color=text_color,
            fontsize=9.5,
            fontweight="bold",
            ha="center",
            va="center",
            bbox=dict(
                boxstyle="round,pad=0.28",
                facecolor=badge_bg,
                edgecolor=badge_edge,
                linewidth=1.2,
            ),
            zorder=8,
        )

    # 6. Draw nets with wire-jump bridges
    jump_radius = 0.075
    for idx, net in enumerate(net_spans):
        color = colors[idx % len(colors)]
        y_track = net["track"] * track_spacing + base_y

        ax.plot(
            [net["start"], net["end"]],
            [y_track, y_track],
            color=color,
            linewidth=2.8,
            solid_capstyle="round",
            label=f"{net['name']} (span={net['span']})",
            zorder=3,
        )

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

        for px in net["pins"]:
            y_bottom = block_y + block_h / 2
            crossed_ys = sorted([
                other["track"] * track_spacing + base_y
                for other in net_spans
                if other["name"] != net["name"]
                and other["track"] < net["track"]
                and other["start"] < px < other["end"]
            ])

            current_y = y_bottom
            for cy in crossed_ys:
                ax.plot(
                    [px, px],
                    [current_y, cy - jump_radius],
                    color=color,
                    linewidth=2.0,
                    zorder=2,
                )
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

            ax.plot(
                [px, px],
                [current_y, y_track],
                color=color,
                linewidth=2.0,
                zorder=2,
            )
            ax.scatter([px], [y_track], color=color, s=45, zorder=5)
            ax.scatter(
                [px],
                [y_bottom],
                color="#38BDF8",
                edgecolor="#0F172A",
                s=40,
                zorder=6,
            )

    # 7. Formatting, legend, and metrics
    total_span = sum(n["span"] for n in net_spans)
    ax.set_title(
        f"{title}\nOrder: <{', '.join(order)}>  |  Total Net Span: {total_span}  |"
        f"  Max Cut Density: {max_cut}  |  Tracks Used: {max_tracks}",
        fontsize=12,
        fontweight="bold",
        pad=14,
    )

    ax.set_xlim(-0.6, len(order) - 0.4)
    ax.set_ylim(-0.6, top_y + 0.45)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([f"Pos {i}" for i in range(len(order))], fontsize=10)
    ax.set_yticks([t * track_spacing + base_y for t in range(1, max_tracks + 1)])
    ax.set_yticklabels(
        [f"Track {t}" for t in range(1, max_tracks + 1)], fontsize=10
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
    plt.show()


# --- Run with the 5-net example from your images ---
nets_example = {
    "N1": {"a", "b"},
    "N2": {"a", "d"},
    "N3": {"a", "c", "e"},
    "N4": {"b", "d"},
    "N5": {"c", "d", "e"},
}

draw_linear_netlist_with_cuts(["a", "b", "d", "c", "e"], nets_example)
