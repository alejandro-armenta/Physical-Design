import matplotlib.pyplot as plt
import matplotlib.patches as patches


def overlaps(rect1, rect2):
    """Returns True if two rectangles (x, y, w, h) have positive overlapping area."""
    x1, y1, w1, h1 = rect1
    x2, y2, w2, h2 = rect2
    return (
        x1 < x2 + w2 and
        x1 + w1 > x2 and
        y1 < y2 + h2 and
        y1 + h1 > y2
    )


def get_bounding_box(placed_blocks):
    """Computes (total_width, total_height, area) of all placed blocks."""
    max_w = max(x + w for x, y, w, h in placed_blocks.values())
    max_h = max(y + h for x, y, w, h in placed_blocks.values())
    return max_w, max_h, max_w * max_h


def generate_candidate_positions(placed_blocks):
    """
    Generates all valid bottom-left attachment points (x, y) along the
    outer top/right edges and concave corners of the existing cluster.
    """
    if not placed_blocks:
        return [(0, 0)]

    # Candidate x-coordinates: 0 and the right edge of every placed block
    xs = {0} | {x + w for x, y, w, h in placed_blocks.values()}
    # Candidate y-coordinates: 0 and the top edge of every placed block
    ys = {0} | {y + h for x, y, w, h in placed_blocks.values()}

    # Return sorted grid intersection points along block boundaries
    return sorted((x, y) for x in xs for y in ys)


def cluster_growth_2d(blocks, order, seed_orientation=None):
    """
    Places blocks one-by-one according to `order`, greedily choosing the
    non-overlapping (x, y) position and (w, h) orientation that minimizes
    the new global bounding box area.
    """
    placed = {}
    history = []

    for step, name in enumerate(order):
        orientations = blocks[name]

        # Seed block placement at (0, 0)
        if step == 0:
            w, h = seed_orientation if seed_orientation else orientations[0]
            placed[name] = (0, 0, w, h)
            bw, bh, area = get_bounding_box(placed)
            history.append((name, placed.copy(), bw, bh, area))
            continue

        best_choice = None
        best_score = None

        candidates = generate_candidate_positions(placed)

        for w, h in orientations:
            for cx, cy in candidates:
                candidate_rect = (cx, cy, w, h)

                # Skip if it overlaps any already-placed block
                if any(overlaps(candidate_rect, existing) for existing in placed.values()):
                    continue

                # Evaluate resulting global bounding box
                temp_placed = {**placed, name: candidate_rect}
                bw, bh, area = get_bounding_box(temp_placed)

                # Primary objective: minimize bounding box area
                # Tie-breakers: prefer lower x + y (tighter to origin) and lower height
                score = (area, cx + cy, bh)

                if best_score is None or score < best_score:
                    best_score = score
                    best_choice = (cx, cy, w, h, bw, bh, area)

        cx, cy, w, h, bw, bh, area = best_choice
        placed[name] = (cx, cy, w, h)
        history.append((name, placed.copy(), bw, bh, area))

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
    plt.show()


# ==========================================
# Textbook Example Execution
# ==========================================
if __name__ == "__main__":
    blocks = {
        'a': [(2, 3), (3, 2)],
        'b': [(2, 1), (1, 2)],
        'c': [(2, 4), (4, 2)],
        'd': [(3, 3)],
        'e': [(6, 1), (1, 6)],
    }
    linear_order = ['a', 'b', 'd', 'e', 'c']

    # Run 2D cluster growth (fixing seed 'a' to (2, 3) to match the textbook trace)
    steps = cluster_growth_2d(blocks, linear_order, seed_orientation=(2, 3))

    for idx, (name, placed, bw, bh, area) in enumerate(steps, 1):
        x, y, w, h = placed[name]
        print(
            f"Step {idx} — Block '{name}': placed at ({x}, {y}) with size {w}×{h} | Bounding Box: {bw}×{bh} (Area = {area})")

    plot_growth_steps(steps)
