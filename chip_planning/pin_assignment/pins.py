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


def _compute_distances_from_center(points, center):

    points_array = np.asarray(points)

    center_array = np.asarray(center)

    differences = points_array - center_array

    distances = np.linalg.norm(differences, axis=1)

    a = distances.tolist()

    return a


def sort_points_clockwise(points, center):

    pts_array = np.asarray(points)

    other = pts_array - center

    angles = np.arctan2(other[:, 1], other[:, 0])

    indices = np.argsort(-angles)

    sorted = pts_array[indices]

    return sorted, indices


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

        # generador de puntos

        white_pins = _get_external_targets_for_block(block, placed, nets)

        n = len(white_pins)

        if n == 0:
            assignments[block] = {}
            continue

        red_pins = _generate_boundary_pin_slots(rect, n)

        # ////////////////////////////////////////////////
        # desde aqui cambiaste tu centro a (xc, yc)

        center = np.array((xc, yc))

        red_dists = _compute_distances_from_center(red_pins, center)

        white_pins_without_net = [(x, y) for _, (x, y) in white_pins]

        white_dists = _compute_distances_from_center(white_pins_without_net, center)

        # estos son escalares

        r_inner = 0.5 * min(red_dists)

        r_outer = 0.5 * (max(red_dists) + min(white_dists))

        # ////////////////////////////////////////////////
        # desde aqui es centrado global

        # angulary sorted lists
        red_angulary_sorted_list, _ = sort_points_clockwise(red_pins, center)

        _, indices = sort_points_clockwise(white_pins_without_net, center)

        # angulary sorted lists
        white_angulary_sorted_list = [white_pins[i] for i in indices]

        # find the optimal cyclic rotation

        # esta como minimizando algo

        best_dist = float("inf")
        best_shift = 0

        for shift in range(n):

            total_dist = 0.0

            # va rotando las conecciones y calcula el de menor distancia euclideana entre todos

            for i in range(n):

                _, white_point = white_angulary_sorted_list[i]

                red_point = red_angulary_sorted_list[(shift + i) % n]

                white = np.asarray(white_point)

                red = np.asarray(red_point)

                vector = white - red

                mag = np.linalg.norm(vector)

                total_dist += mag

            if total_dist < best_dist:

                best_dist = total_dist
                best_shift = shift

                print("best dist", best_dist, best_shift)

        # se va rotando en todos por todos

        print("best dist", best_dist, best_shift)

        break
