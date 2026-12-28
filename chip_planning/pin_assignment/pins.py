import numpy as np


def _get_external_targets_for_block(block, placed, nets):
    """
    finds the external white pin targets for every net connected to block.
    same number of pins
    (x, y)

    """

    list_ = sorted(nets.items())

    # estos son puntos (x, y)
    targets = []

    for net, blocks_connected_to_net in list_:

        # aqui checas si el net esta conectado al bloque
        if block not in blocks_connected_to_net:
            continue

        # aqui son todos los bloques menos el que estas checando
        other_blocks = [i for i in blocks_connected_to_net if i != block]

        if len(other_blocks) == 1:
            # 2 pin net

            a = other_blocks[0]

            x, y, w, h = placed[a]

            cx = x + w / 2.0
            cy = y + h / 2.0

            targets.append((net, (cx, cy)))

        elif len(other_blocks) >= 2:
            # multi pin net

            # i have to grab the centroid of the bounding box made by the centroids of each block connected to net

            pts = []

            for b in blocks_connected_to_net:

                x, y, w, h = placed[b]

                cx = x + w / 2.0
                cy = y + h / 2.0

                pts.append((cx, cy))

            xlist = []
            ylist = []

            for p in pts:

                x, y = p

                xlist.append(x)
                ylist.append(y)

            minx = min(xlist)
            maxx = max(xlist)

            miny = min(ylist)
            maxy = max(ylist)

            minpoint = np.array((minx, miny))
            maxpoint = np.array((maxx, maxy))

            center = (minpoint + maxpoint) / 2.0

            center_as_tuple = tuple(center.tolist())

            targets.append((net, center_as_tuple))

        else:
            raise ValueError("Invalid net length == 0.")

    return targets


def _generate_boundary_pin_slots(rect, num_pins):
    """

    Generates num pins avenly spaced red pins along a blocks perimeter

    unfolds a perimeter into a 1d line of length perimeter

    divides it into num pins equal intervals and maps the midpoint of each interval back onto the rectangles boundary

    without landing directly on sharp corner

    0 to perimeter from x y in bottom left corner 

    moving counter clockwise around the block.

    -- ------- -- --------

    keeping pins strictly on flat edges where physical routing tracks can attach cleanly

    no los puedes poner en los corners 

    en los edges si

    """

    x, y, w, h = rect

    perimeter = (w + h) * 2.0

    if num_pins <= 0:
        return []

    step = perimeter / num_pins

    slots = []

    for i in range(num_pins):
        # print(i)

        # 0, 0

        d = (i + 0.5) * step

        if d < w:

            cx = x + d

            cy = y

            # no porque como son internos no necesitan esa informacion
            slots.append((cx, cy))

        elif d < w + h:

            cx = x + w

            cy = y + d - w

            slots.append((cx, cy))

        elif d < w + h + w:

            # solo el pedacito de arriba

            cx = x + w - (d - w - h)

            cy = y + h

            slots.append((cx, cy))

        elif d < w + h + w + h:

            cx = x

            # solo el pedacito de la izquierda

            cy = y + h - (d - w - h - w)

            slots.append((cx, cy))

    return slots


def assign_pins_concentric_circles(placed, nets):
    """
    determine inner circle radii around block center
    determine outer circle radii around block center

    project red and white pins onto each circle and sort by angle.

    generate cyclic 1 to 1 mappings in angular order
    pick the cyclic shift with the minimum total euclidean distance.

    """

    assignments = {}

    for block, rect in placed.items():

        x, y, w, h = rect

        xc = x + w / 2.0
        yc = y + h / 2.0

        # estos son los puntos externos
        white_pins = _get_external_targets_for_block(block, placed, nets)

        n = len(white_pins)

        if n == 0:
            assignments[block] = {}
            continue

        red_pins = _generate_boundary_pin_slots(rect, n)

        center = np.array((xc, yc))

        red_dists = []

        for x, y in red_pins:

            point = np.array((x, y))

            a = (point - center)

            b = np.linalg.norm(a)

            red_dists.append(b)

        print(red_dists)

        # print(white_pins)

        white_dists = []

        for _, (x, y) in white_pins:

            point = np.array((x, y))

            a = (point - center)

            b = np.linalg.norm(a)

            white_dists.append(b)

        print(white_dists)
