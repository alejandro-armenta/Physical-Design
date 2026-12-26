import matplotlib.pyplot as plt
import matplotlib.patches as patches


def compute_edges(rect1):

    x1, y1, w1, h1 = rect1

    x2 = x1 + w1
    y2 = y1 + h1

    return x1, y1, x2, y2


def overlaps(rect1, rect2):
    """
    these are axis aligned bounding boxes
    computes overlaps between these
    """

    x1_a, y1_a, x2_a, y2_a = compute_edges(rect1)

    x1_b, y1_b, x2_b, y2_b = compute_edges(rect2)

    a = (
        ((y2_a - y1_b) > 0) and
        ((y1_a - y2_b) < 0) and
        ((x2_a - x1_b) > 0) and
        ((x1_a - x2_b) < 0)
    )

    return a


def get_bounding_box(placed):
    """
    copute bounding box of all placed blocks.
    """

    # x y w h

    # es una busqueda exaustiva en todos los bloques puestos

    max_w = max([x + w for x, y, w, h in placed.values()])

    max_h = max([y + h for x, y, w, h in placed.values()])

    area = max_w * max_h

    return max_w, max_h, area


def generate_candidate_positions(placed):
    """

    makes cross product of all xs and ys

    """

    if not placed:
        a = [(0, 0)]
        return a

    a = {x + w for x, y, w, h in placed.values()}

    b = {y + h for x, y, w, h in placed.values()}

    xs = {0} | a

    ys = {0} | b

    a = [(x, y) for x in xs for y in ys]

    b = sorted(a)

    return b


def place_first_block(seed_orientation, orientations, placed, history, block):

    w, h = seed_orientation if seed_orientation else orientations[0]

    placed[block] = (0, 0, w, h)

    bw, bh, area = get_bounding_box(placed)

    history.append((block, placed.copy(), bw, bh, area))


def overlaps_any_placed_block(placed, candidate_rectangle):

    a = [overlaps(candidate_rectangle, placed_rectangle)
         for placed_rectangle in placed.values()]

    return any(a)


def calculate_score(placed, block, candidate_rectangle):

    possible_placed = {**placed, block: candidate_rectangle}

    bb = get_bounding_box(possible_placed)

    bw, bh, area = bb

    score = (area, candidate_rectangle[0] + candidate_rectangle[1], bh)

    return score, bw, bh, area


def get_best_choice(candidate_rectangles, placed, block):

    best_choice = None
    best_score = None

    for candidate_rectangle in candidate_rectangles:

        if overlaps_any_placed_block(placed, candidate_rectangle):
            continue

        score, bw, bh, area = calculate_score(placed, block, candidate_rectangle)

        if best_score is None or score < best_score:
            best_score = score
            best_choice = candidate_rectangle + (bw, bh, area)

    return best_choice


def place_other_blocks(placed, orientations, block, history):

    positions = generate_candidate_positions(placed)

    candidate_rectangles = [(cx, cy, w, h) for w, h in orientations for cx, cy in positions]

    best_choice = get_best_choice(candidate_rectangles, placed, block)

    cx, cy, w, h, bw, bh, area = best_choice

    placed[block] = (cx, cy, w, h)

    history.append((block, placed.copy(), bw, bh, area))


def cluster_growth_2d(block_dimensions, order, seed_orientation):

    placed = {}
    history = []

    for i, block in enumerate(order):

        orientations = block_dimensions[block]

        if i == 0:
            place_first_block(seed_orientation, orientations, placed, history, block)

        else:
            place_other_blocks(placed, orientations, block, history)

    # print(placed)

    # print(history)

    return history


def plot_growth_steps(history):
    """Plots each step of the 2D cluster growth sequence side-by-side."""
    num_steps = len(history)
    fig, axes = plt.subplots(1, num_steps, figsize=(3.6 * num_steps, 4.2))

    # Determine shared axis bounds from the final step
    final_w, final_h = history[-1][2], history[-1][3]
    lim_w = final_w + 1
    lim_h = final_h + 1

    for idx, (latest_block, placed, bw, bh, area) in enumerate(history):
        ax = axes[idx]

        # Draw global bounding box in crimson
        bbox = patches.Rectangle(
            (0, 0), bw, bh,
            linewidth=2.2, edgecolor='crimson', facecolor='none', zorder=4
        )
        ax.add_patch(bbox)

        # Draw each placed block (highlight newest block in darker blue)
        for name, (x, y, w, h) in placed.items():
            is_new = (name == latest_block)
            face_color = '#2b5c8f' if is_new else '#8fb4d9'
            text_color = 'white' if is_new else '#111111'

            rect = patches.Rectangle(
                (x, y), w, h,
                linewidth=1.2, edgecolor='#1a2530',
                facecolor=face_color, zorder=2
            )
            ax.add_patch(rect)
            ax.text(
                x + w / 2, y + h / 2,
                f"{name}\n({w}×{h})",
                ha='center', va='center',
                color=text_color, fontweight='bold', fontsize=9.5, zorder=3
            )

        ax.set_xlim(0, lim_w)
        ax.set_ylim(0, lim_h)
        ax.set_xticks(range(0, lim_w + 1))
        ax.set_yticks(range(0, lim_h + 1))
        ax.set_aspect('equal')
        ax.grid(True, linestyle=':', alpha=0.6)
        ax.set_xlabel("Width (w)")
        if idx == 0:
            ax.set_ylabel("Height (h)")
        ax.set_title(
            f"Step {idx + 1}: +{latest_block}\nBox: {bw}×{bh} (Area={area})", fontsize=10.5)

    plt.tight_layout()
    plt.savefig("cluster_growth.png")
