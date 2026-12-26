import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches


def _generate_boundary_pin_slots(rect, num_pins):
    """Generates `num_pins` evenly spaced red pin slots along a block's perimeter."""
    x, y, w, h = rect
    if num_pins <= 0:
        return []

    perimeter = 2.0 * (w + h)
    step = perimeter / num_pins
    slots = []

    for i in range(num_pins):
        # Start slightly offset so pins don't land squarely on corners
        d = (i + 0.5) * step
        if d < w:  # Bottom edge (left -> right)
            slots.append((x + d, y))
        elif d < w + h:  # Right edge (bottom -> top)
            slots.append((x + w, y + (d - w)))
        elif d < 2 * w + h:  # Top edge (right -> left)
            slots.append((x + w - (d - w - h), y + h))
        else:  # Left edge (top -> bottom)
            slots.append((x, y + h - (d - 2 * w - h)))

    return slots


def _get_external_targets_for_block(block, placed, nets):
    """Finds the external white pin targets for every net connected to `block`."""
    targets = []
    for net_name, net_blocks in sorted(nets.items()):
        if block not in net_blocks:
            continue

        other_blocks = [b for b in net_blocks if b != block]
        if len(other_blocks) == 1:
            # 2-pin net: target is the connected neighbor block's center
            ox, oy, ow, oh = placed[other_blocks[0]]
            targets.append((net_name, (ox + ow / 2.0, oy + oh / 2.0)))
        else:
            # Multi-pin net: target is the net's bounding-box midpoint
            pts = [
                (placed[b][0] + placed[b][2] / 2.0, placed[b][1] + placed[b][3] / 2.0)
                for b in net_blocks
            ]
            cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2.0
            cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2.0
            targets.append((net_name, (cx, cy)))

    return targets


def assign_pins_concentric_circles(placed, nets):
    """
    Runs the 4-step Concentric Circle Pin Assignment algorithm for every block:
      1. Determine inner & outer circle radii around block center.
      2. Project red (block) and white (external) pins onto circles and sort by angle.
      3. Generate cyclic 1-to-1 mappings in angular order.
      4. Pick the cyclic shift with the minimum total Euclidean distance.
    """
    assignments = {}

    for block, rect in placed.items():
        x, y, w, h = rect
        xc, yc = x + w / 2.0, y + h / 2.0

        targets = _get_external_targets_for_block(block, placed, nets)
        n = len(targets)
        if n == 0:
            assignments[block] = {}
            continue

        red_pins = _generate_boundary_pin_slots(rect, n)

        # Step 1: Radii (inner < all red pins, outer between red and white pins)
        red_dists = [math.hypot(px - xc, py - yc) for px, py in red_pins]
        white_dists = [math.hypot(wx - xc, wy - yc) for _, (wx, wy) in targets]
        r_inner = 0.5 * min(red_dists)
        r_outer = 0.5 * (max(red_dists) + min(white_dists))

        # Step 2: Project onto circles & sort clockwise (descending angle)
        inner_sorted = sorted(
            red_pins,
            key=lambda p: math.atan2(p[1] - yc, p[0] - xc),
            reverse=True,
        )
        outer_sorted = sorted(
            targets,
            key=lambda item: math.atan2(item[1][1] - yc, item[1][0] - xc),
            reverse=True,
        )

        # Steps 3 & 4: Evaluate all N cyclic shifts to minimize Euclidean distance
        best_shift = 0
        best_dist = float("inf")

        for shift in range(n):
            total_dist = 0.0
            for i in range(n):
                _, white_pt = outer_sorted[i]
                red_pt = inner_sorted[(i + shift) % n]
                total_dist += math.hypot(white_pt[0] - red_pt[0], white_pt[1] - red_pt[1])

            if total_dist < best_dist:
                best_dist = total_dist
                best_shift = shift

        # Store final 1-to-1 mapping for this block
        block_map = {}
        for i in range(n):
            net_name, white_pt = outer_sorted[i]
            red_pt = inner_sorted[(i + best_shift) % n]
            block_map[net_name] = {
                "block_pin": red_pt,
                "target_pin": white_pt,
                "r_inner": r_inner,
                "r_outer": r_outer,
            }

        assignments[block] = block_map

    return assignments


def compute_pin_hpwl(assignments, nets):
    """Computes Half-Perimeter Wirelength (HPWL) using the actual assigned red block pins."""
    hpwl_total = 0.0

    for net_name, net_blocks in nets.items():
        pts = [assignments[b][net_name]["block_pin"] for b in net_blocks]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        hpwl_total += (max(xs) - min(xs)) + (max(ys) - min(ys))

    return hpwl_total


def _inset_pin_for_display(pin, rect, inset=0.14):
    """Nudges a boundary pin slightly inside its own block for clear visualization."""
    px, py = pin
    x, y, w, h = rect
    dx, dy = 0.0, 0.0

    if math.isclose(px, x, abs_tol=1e-6):
        dx = inset
    elif math.isclose(px, x + w, abs_tol=1e-6):
        dx = -inset

    if math.isclose(py, y, abs_tol=1e-6):
        dy = inset
    elif math.isclose(py, y + h, abs_tol=1e-6):
        dy = -inset

    return (px + dx, py + dy)


def plot_concentric_pin_assignment(
    best_state, nets, assignments, filename="pin_assignment.png"
):
    """Plots the final SA floorplan with inset block-colored pins, net labels, and true pin HPWL."""
    placed = best_state["placed"]
    bw, bh = best_state["bw"], best_state["bh"]
    pin_hpwl = compute_pin_hpwl(assignments, nets)

    net_colors = plt.cm.tab10.colors
    net_color_map = {
        net: net_colors[idx % len(net_colors)]
        for idx, net in enumerate(sorted(nets.keys()))
    }

    block_colors = plt.cm.Set2.colors
    block_color_map = {
        block: block_colors[idx % len(block_colors)]
        for idx, block in enumerate(sorted(placed.keys()))
    }

    # Compute display coordinates with a small inward inset so abutting pins don't overlap
    display_pins = {
        block: {
            net_name: _inset_pin_for_display(info["block_pin"], placed[block])
            for net_name, info in block_map.items()
        }
        for block, block_map in assignments.items()
    }

    fig, ax = plt.subplots(figsize=(8.5, 6.8))

    # Draw chip bounding box
    ax.add_patch(
        patches.Rectangle(
            (0, 0), bw, bh, linewidth=2.2, edgecolor="crimson", facecolor="none", zorder=4
        )
    )

    # Draw blocks using their assigned block colors
    for name in sorted(placed.keys()):
        x, y, w, h = placed[name]
        b_color = block_color_map[name]
        ax.add_patch(
            patches.Rectangle(
                (x, y),
                w,
                h,
                linewidth=1.5,
                edgecolor="#1a2530",
                facecolor=b_color,
                alpha=0.55,
                zorder=2,
            )
        )
        ax.text(
            x + w / 2.0,
            y + h / 2.0,
            f"{name}\n({w}×{h})",
            ha="center",
            va="center",
            fontweight="bold",
            fontsize=9.5,
            zorder=3,
        )

    # Draw net connections using inset display pins
    for net_name, net_blocks in sorted(nets.items()):
        color = net_color_map[net_name]
        pts = [display_pins[b][net_name] for b in sorted(net_blocks)]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]

        if len(pts) == 2:
            ax.plot(
                xs,
                ys,
                color=color,
                linewidth=2.2,
                alpha=0.95,
                label=net_name,
                zorder=5,
            )
        else:
            cx = (min(xs) + max(xs)) / 2.0
            cy = (min(ys) + max(ys)) / 2.0
            for idx, (px, py) in enumerate(pts):
                ax.plot(
                    [px, cx],
                    [py, cy],
                    color=color,
                    linewidth=2.2,
                    alpha=0.95,
                    label=net_name if idx == 0 else None,
                    zorder=5,
                )
            ax.scatter(
                [cx], [cy], color=color, edgecolor="#111111", s=36, marker="D", zorder=6
            )

    # Draw inset pins colored by parent block + net labels (N1-N6)
    for block, block_map in sorted(display_pins.items()):
        b_color = block_color_map[block]
        x, y, w, h = placed[block]
        xc, yc = x + w / 2.0, y + h / 2.0

        for net_name, (px, py) in block_map.items():
            ax.scatter(
                [px],
                [py],
                color=b_color,
                edgecolor="#111111",
                linewidth=1.3,
                s=65,
                zorder=7,
            )

            # Offset label slightly further inward toward the block center so it stays inside its block
            vx, vy = xc - px, yc - py
            norm = math.hypot(vx, vy) or 1.0
            lx = px + (vx / norm) * 0.24
            ly = py + (vy / norm) * 0.24

            ax.text(
                lx,
                ly,
                net_name,
                fontsize=7.5,
                fontweight="bold",
                color="#111111",
                ha="center",
                va="center",
                bbox=dict(
                    boxstyle="round,pad=0.12",
                    facecolor="white",
                    edgecolor="none",
                    alpha=0.75,
                ),
                zorder=8,
            )

    ax.set_xlim(-0.5, bw + 0.5)
    ax.set_ylim(-0.5, bh + 0.5)
    ax.set_xticks(range(0, bw + 1))
    ax.set_yticks(range(0, bh + 1))
    ax.set_aspect("equal")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.set_xlabel("Width (w)")
    ax.set_ylabel("Height (h)")
    ax.set_title(
        f"Concentric Circle Pin Assignment (Inset Pins & Net Labels)\n"
        f"Box: {bw}×{bh} (Area={best_state['area']}, Center HPWL={best_state['hpwl']:.2f}, Pin HPWL={pin_hpwl:.2f})",
        fontsize=10.5,
    )
    ax.legend(loc="upper right", title="Nets", fontsize=8.5, framealpha=0.9)

    plt.tight_layout()
    plt.savefig(filename)


