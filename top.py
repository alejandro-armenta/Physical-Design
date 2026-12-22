from linear_ordering import linear_ordering, draw_linear_netlist_clean

blocks = ['a', 'b', 'c', 'd', 'e']

print(blocks)

nets = {
    "N1": {"a", "b"},
    "N2": {'a', 'd'},
    "N3": {"a", "c", "e"},
    "N4": {'b', 'd'},
    'N5': {'c', 'd', 'e'}
}

print(nets)

order = linear_ordering(blocks, nets, start_block='a')

draw_linear_netlist_clean(order, nets, "optimized.png")

draw_linear_netlist_clean(['a', 'b', 'c', 'd', 'e'], nets, "alphabetical.png")

draw_linear_netlist_clean(['a', 'c', 'b', 'e', 'd'], nets, "worst.png")
