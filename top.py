
# find the minimum area floorplan F using both horizontal and vertical composition
# and its corresponding slicing tree

from block import Block, solve_slicing_tree, plot_individual_shapes

# esta es la funcion

a = Block("a", [(3, 1), (3, 2), (4, 4), (1, 3)])
b = Block("b", [(2, 2), (4, 1)])

plot_individual_shapes([a, b])

# ahora solo necesitas combinarlas

# solo te puedes ir hacia arriba o hacia la derecha que significa mas peor que no quieres


# combinacion vertical de a y b
f_horizontal = solve_slicing_tree(('H', a, b))

# combinacion horizontal de a y b
f_vertical = solve_slicing_tree(('V', a, b))

# solo hiciste una combinacion por que el arbol no tiene mas Hs
print(f_horizontal)
print(f_vertical)

# se van combinando horizontalmente o verticalmente
# for label, tree in trees:
#     # this computes the combined shape function of both a and b
#     # you need a tree to create combined shape function sino no se puede
#     solve_slicing_tree(tree)
