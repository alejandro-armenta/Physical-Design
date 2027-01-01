from wirelength.chip import chip

a = chip()

total_length, edges = a.total_weighted_wirelength()

print(total_length)

# es un diccionario con las nets
print(edges)

a.plot_rmst_grid(edges, total_length)
