from chip_planning.chip_planning import plan_chip

blocks = ['a', 'b', 'c', 'd', 'e']

nets = {
    "N1": {"a", "b"},
    "N2": {'a', 'd'},
    "N3": {"a", "c", "e"},
    "N4": {'b', 'd'},
    'N5': {'c', 'd', 'e'},
    "N6": {'d', 'e'}
}

block_dimensions = {
    'a': [(2, 3), (3, 2)],
    'b': [(2, 1), (1, 2)],
    'c': [(2, 4), (4, 2)],
    'd': [(3, 3)],
    'e': [(6, 1), (1, 6)]
}


plan_chip(blocks, nets, block_dimensions)
