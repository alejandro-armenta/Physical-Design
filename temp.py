class Block:
    def __init__(self, name, orientations):
        """
        orientations: list of (width, height) tuples
        """
        self.name = name
        # Store as (w, h, trace_dict) sorted by increasing width
        self.points = self._prune([
            (w, h, {name: (w, h)}) for w, h in orientations
        ])

    @staticmethod
    def _prune(points):
        """
        Keep only non-dominated corner points:
        As width strictly increases, height must strictly decrease.
        """
        # Sort by width ascending, then height ascending
        points.sort(key=lambda p: (p[0], p[1]))
        pruned = []
        for w, h, trace in points:
            if not pruned:
                pruned.append((w, h, trace))
            elif w > pruned[-1][0] and h < pruned[-1][1]:
                pruned.append((w, h, trace))
        return pruned


def combine_vertical(shape1, shape2):
    """
    Stack two blocks vertically (Horizontal cut 'H'):
    w_total = max(w1, w2)
    h_total = h1 + h2
    """
    # Points are sorted by width ascending, height descending
    i, j = 0, 0
    combined = []

    while i < len(shape1) and j < len(shape2):
        w1, h1, tr1 = shape1[i]
        w2, h2, tr2 = shape2[j]

        w_new = max(w1, w2)
        h_new = h1 + h2
        combined.append((w_new, h_new, {**tr1, **tr2}))

        # Advance the pointer with the smaller width to step through critical widths
        if w1 < w2:
            i += 1
        elif w2 < w1:
            j += 1
        else:
            i += 1
            j += 1

    return Block._prune(combined)


def combine_horizontal(shape1, shape2):
    """
    Place two blocks side-by-side (Vertical cut 'V'):
    w_total = w1 + w2
    h_total = max(h1, h2)
    """
    # Step through decreasing heights (which corresponds to index 0 -> end)
    i, j = 0, 0
    combined = []

    while i < len(shape1) and j < len(shape2):
        w1, h1, tr1 = shape1[i]
        w2, h2, tr2 = shape2[j]

        w_new = w1 + w2
        h_new = max(h1, h2)
        combined.append((w_new, h_new, {**tr1, **tr2}))

        # Advance the pointer with the larger height to step through critical heights
        if h1 > h2:
            i += 1
        elif h2 > h1:
            j += 1
        else:
            i += 1
            j += 1

    return Block._prune(combined)


def solve_slicing_tree(tree):
    """
    Recursively evaluates a slicing tree.
    tree: either a Block object or a tuple ('H' | 'V', left_subtree, right_subtree)
    """
    if isinstance(tree, Block):
        return tree.points

    cut_type, left, right = tree
    left_shape = solve_slicing_tree(left)
    right_shape = solve_slicing_tree(right)

    if cut_type == 'H':    # Horizontal cut -> Vertical stacking
        return combine_vertical(left_shape, right_shape)
    elif cut_type == 'V':  # Vertical cut -> Horizontal side-by-side
        return combine_horizontal(left_shape, right_shape)
    else:
        raise ValueError(f"Unknown cut type: {cut_type}")


# ==========================================
# Example from your textbook (Blocks a and b)
# ==========================================
if __name__ == "__main__":
    a = Block("a", [(1, 3), (3, 1)])
    b = Block("b", [(2, 2), (4, 1)])

    # 1. Vertical Composition (Horizontal cut 'H')
    vert_points = solve_slicing_tree(('H', a, b))
    print("--- Vertical Composition (H-cut) ---")
    for w, h, trace in vert_points:
        print(f"Box: {w} x {h} (Area = {w*h}) -> Orientations: {trace}")

    # 2. Horizontal Composition (Vertical cut 'V')
    horiz_points = solve_slicing_tree(('V', a, b))
    print("\n--- Horizontal Composition (V-cut) ---")
    for w, h, trace in horiz_points:
        print(f"Box: {w} x {h} (Area = {w*h}) -> Orientations: {trace}")

    # 3. Overall Best Solution
    all_candidates = [('H', *pt) for pt in vert_points] + [('V', *pt) for pt in horiz_points]
    best_cut, best_w, best_h, best_trace = min(all_candidates, key=lambda x: x[1] * x[2])

    print("\n=== Optimal Floorplan ===")
    print(
        f"Cut Type : {best_cut} ({'Vertical Cut / Side-by-Side' if best_cut == 'V' else 'Horizontal Cut / Stacked'})")
    print(f"Dimensions: {best_w} x {best_h}")
    print(f"Min Area  : {best_w * best_h}")
    print(f"Blocks    : {best_trace}")
