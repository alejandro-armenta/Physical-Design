

def _get_external_targets_for_block(block, placed, nets):
    """
    finds the external white pin targets for every net connected to block.
    same number of pins 
    (x, y)

    """

    list_ = sorted(nets.items())

    for net, blocks_connected_to_net in list_:

        if block not in blocks_connected_to_net:
            continue

        other_blocks = [i for i in blocks_connected_to_net if i != block]

        if len(other_blocks) == 1:
            # 2 pin net
            pass

        elif len(other_blocks) >= 2:
            # multi pin net
            pass

        else:
            raise ValueError("Invalid net length == 0.")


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

        # one for every net touching block

        # for a 2 pin net it is the other blocks center
        # for a 3 pin net it is the net bounding box center.

        _get_external_targets_for_block(block, placed, nets)
        # print(rect)

        pass
