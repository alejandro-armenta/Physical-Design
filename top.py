from chip import chip

a = chip()

total_length, edges = a.total_weighted_wirelength()

stats = a.compute_cut_sizes(edges)

print(stats)

# a.plot_rmst_grid(edges, total_length)

a.plot_rmst_with_cutlines(edges, stats)
