
import random

from floorplan2sequence import floorplan2sequence
from sequence2floorplan import sequence2floorplan


def placed_to_sequence_pair(placed):
    """
    converts an existing non overlapping dict {block: (x,y,w,h)}
    into a sequence pair splus, sminus 
    """

    a = floorplan2sequence()

    graph_plus, graph_minus = a.get_sequence(placed)

    return graph_plus, graph_minus


def pack_sequence_pair(splus, sminus, orientations):

    a = sequence2floorplan()

    packed_blocks, total_w, total_h, total_area = a.pack_sequence_pairs(splus, sminus, orientations)

    return packed_blocks, total_w, total_h, total_area


def simulated_annealing_sp(history, block_dimensions, nets, initial_temp=80.0, final_temp=0.05, cooling_rate=0.94, moves_per_temperature=30, alpha=0.7, beta=0.3, seed=42):

    random.seed(seed)

    init = history[-1][1]

    curr_sp, curr_sn = placed_to_sequence_pair(init)

    curr_orient = {block: (w, h) for block, (x, y, w, h) in init.items()}

    # cost : alpha * area + beta * hpwl

    curr_placed, curr_bw, curr_bh, curr_area = pack_sequence_pair(curr_sp, curr_sn, curr_orient)
