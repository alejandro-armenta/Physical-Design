def overlaps(rect1, rect2):
    """
    these are axis aligned bounding boxes 
    computes overlaps between these

    """
    x1, y1, w1, h1 = rect1
    x2, y2, w2, h2 = rect2

    pass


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


def place_other_blocks(placed, orientations, block):

    positions = generate_candidate_positions(placed)

    for w, h in orientations:

        for cx, cy in positions:

            candidate_rectangle = (cx, cy, w, h)

            # si overlapea lo mandas con algun placed lo ignoras no lo pones

            a = [overlaps(candidate_rectangle, placed_rectangle)
                 for placed_rectangle in placed]

            if any(a):
                continue

    best_choice = (0, 0, 0, 0)

    placed[block] = best_choice


def cluster_growth_2d(block_dimensions, order, seed_orientation):

    placed = {}
    history = []

    # todos los bloques
    for i, block in enumerate(order):

        orientations = block_dimensions[block]

        if i == 0:

            # pones los demas

            place_first_block(seed_orientation, orientations, placed, history, block)

        else:

            # pones los demas

            place_other_blocks(placed, orientations, block)

            break
