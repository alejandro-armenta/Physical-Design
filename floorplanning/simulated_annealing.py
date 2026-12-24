
import random

from floorplan2sequence import floorplan2sequence
from sequence2floorplan import sequence2floorplan


def placed_to_sequence_pair(placed, image_name):
    """
    converts an existing non overlapping dict {block: (x,y,w,h)}
    into a sequence pair splus, sminus 
    """

    a = floorplan2sequence()

    graph_plus, graph_minus = a.get_sequence(placed, image_name)

    return graph_plus, graph_minus


def pack_sequence_pair(splus, sminus, orientations):

    a = sequence2floorplan()

    packed_blocks, total_w, total_h, total_area = a.pack_sequence_pairs(splus, sminus, orientations)

    return packed_blocks, total_w, total_h, total_area


def compute_hpwl(placed, nets):
    """
    computes half perimeter wirelength using block centers.

    estimates the wirelength of each net 

    find the pin coordinates block centers
    """

    hpwl_total = 0.0

    for net, blocks_for_net in nets.items():

        xs = []
        ys = []

        for b in blocks_for_net:
            # x, y, w, h

            x0, y0, w, h = placed[b]

            xcenter = x0 + (w / 2.0)
            ycenter = y0 + (h / 2.0)

            xs.append(xcenter)
            ys.append(ycenter)

        bbox_width = max(xs) - min(xs)

        bbox_height = max(ys) - min(ys)

        hpwl = bbox_width + bbox_height

        hpwl_total += hpwl

    # print(hpwl_total)

    return hpwl_total


def evaluate_cost(placed, area, nets, alpha, beta):

    hpwl = compute_hpwl(placed, nets)

    # que tan largo son los cables y que tan grande es el area del chip
    cost = alpha * area + beta * hpwl

    return cost, hpwl


def perturb_sequence_pair(curr_sp, curr_sm, curr_orient, block_dimensions):
    """

    """

    


def simulated_annealing_sp(history, block_dimensions, nets, initial_temp=80.0, final_temp=0.05, cooling_rate=0.94, moves_per_temperature=30, alpha=0.7, beta=0.3, seed=42):

    random.seed(seed)

    init = history[-1][1]

    curr_sp, curr_sm = placed_to_sequence_pair(init, "first.png")

    curr_orient = {block: (w, h) for block, (x, y, w, h) in init.items()}

    curr_placed, curr_bw, curr_bh, curr_area = pack_sequence_pair(curr_sp, curr_sm, curr_orient)

    placed_to_sequence_pair(curr_placed, "second.png")

    curr_cost, curr_hpwl = evaluate_cost(curr_placed, curr_area, nets, alpha, beta)

    best_state = {
        "s_plus": curr_sp.copy(),
        "s_minus": curr_sm.copy(),
        "orientations": curr_orient.copy(),
        "placed": curr_placed.copy(),
        "bw": curr_bw,
        "bh": curr_bh,
        "area": curr_area,
        "hpwl": curr_hpwl,
        "cost": curr_cost
    }

    # print(best_state)

    temp = initial_temp

    while temp > final_temp:

        for _ in range(moves_per_temperature):

            # estas son las reglas de rotacion de cada bloque
            # le pasas la current orientation y las otras opciones para generar rotaciones

            perturb_sequence_pair(curr_sp, curr_sm, curr_orient, block_dimensions)

        # reducing temperature 6% each time after 30 moves
        temp *= cooling_rate
