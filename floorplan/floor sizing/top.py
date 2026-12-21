
# find the minimum area floorplan F using both horizontal and vertical composition
# and its corresponding slicing tree

from block import Block, solve_slicing_tree, plot_individual_shapes, compute_coordinates, plot_shape_and_floorplan

# esta es la funcion

a = Block("a", [(3, 1), (3, 2), (4, 4), (1, 3)])
b = Block("b", [(2, 2), (4, 1)])

plot_individual_shapes([a, b])

candidates = []
for tree in [('H', a, b), ('V', a, b)]:
    for w, h, trace in solve_slicing_tree(tree):
        candidates.append((tree, w, h, trace))

print(candidates)

best_tree, best_w, best_h, best_trace = min(candidates, key=lambda x: x[1] * x[2])

# encontraste el mejor empaquetado de 2 bloques

print(best_tree, best_trace)

block_coords, total_w, total_h = compute_coordinates(best_tree, best_trace)

# slicing floorplans
