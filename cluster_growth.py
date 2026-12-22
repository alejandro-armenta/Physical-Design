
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

    # por seguridad
    if not placed:
        a = [(0, 0)]
        return a

    # ys = []

    a = {x + w for x, y, w, h in placed.values()}

    b = {y + h for x, y, w, h in placed.values()}

    xs = {0} | a

    ys = {0} | b

    # print(xs)
    # print(ys)

    # print({0} | b)

    a = [(x, y) for x in xs for y in ys]

    # solo puedes juntar una de las de arriba con una de las de abajo

    # print(a)

    # sorted se fija en el primer elemento y lo pone primero despues se fija en el segundo y asi
    # estas son posiciones candidatas para el proximo bloque asi que si tienen que ir sorteadas
    # por x la mas bajita primero

    b = sorted(a)
    # print(sorted(a))

    return b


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

            print(positions)

            break

    # dentro de history copias el bloque ultimo anadido y ese es el primer termino de la tuple
    # print(history)
