from chip import chip

a = chip()

total_length, edges = a.total_weighted_wirelength()

# este paso va antes

a.compute_cut_sizes(edges)

# print(total_length)

# es un diccionario con las nets
# print(edges)

a.plot_rmst_grid(edges, total_length)
