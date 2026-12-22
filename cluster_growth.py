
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

    xs = []
    ys = []

    return [(x, y) for x in xs for y in ys]


def cluster_growth_2d(block_dimensions, order, seed_orientation):

    placed = {}
    history = []

    # aqui ya esta ordenado nadamas los pones
    for i, block in enumerate(order):

        orientations = block_dimensions[block]

        if i == 0:

            w, h = seed_orientation if seed_orientation else orientations[0]

            placed[block] = (0, 0, w, h)

            bw, bh, area = get_bounding_box(placed)

            history.append((block, placed.copy(), bw, bh, area))

        else:

            # forms a grid of candidate cx cy botoom left corners.

            # attachment points along the outer edges and inner corners of the already placed blocks
            # hanan grid principle

            positions = generate_candidate_positions(placed)

            pass

    # dentro de history copias el bloque ultimo anadido y ese es el primer termino de la tuple
    print(history)
