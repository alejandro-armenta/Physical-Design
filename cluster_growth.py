
def get_bounding_box(placed):
    """
    copute bounding box of all placed blocks.
    """

    pass


def cluster_growth_2d(block_dimensions, order, seed_orientation):

    placed = {}
    history = []

    # aqui ya esta ordenado nadamas los pones
    for i, block in enumerate(order):

        orientations = block_dimensions[block]

        if i == 0:

            w, h = seed_orientation if seed_orientation else orientations[0]

            print(w, h)

            placed[block] = (0, 0, w, h)

            print(placed)

            # total bounding box of all placed blocks at the moment
            bw, bh, area = get_bounding_box(placed)

            # placed te dice donde esta puesto cada uno
            # y ese te dice toda el area de placed
            history.append((block, placed.copy(), bw, bh, area))

        else:
            pass
