
from cluster_growth import cluster_growth_2d, plot_growth_steps
from linear_ordering import linear_ordering, draw_linear_netlist_clean

blocks = ['a', 'b', 'c', 'd', 'e']

# print(blocks)

nets = {
    "N1": {"a", "b"},
    "N2": {'a', 'd'},
    "N3": {"a", "c", "e"},
    "N4": {'b', 'd'},
    'N5': {'c', 'd', 'e'},
    "N6": {'d', 'e'}
}

order = linear_ordering(blocks, nets, start_block='a')

draw_linear_netlist_clean(order, nets, "optimized.png")

block_dimensions = {
    'a': [(2, 3), (3, 2)],
    'b': [(2, 1), (1, 2)],
    'c': [(2, 4), (4, 2)],
    'd': [(3, 3)],
    'e': [(6, 1), (1, 6)]
}

# this is the orientation of the first block
history = cluster_growth_2d(block_dimensions, order, seed_orientation=(2, 3))

print(history)

plot_growth_steps(history)
