from floorplanning.cluster_growth import cluster_growth_2d, plot_growth_steps
from floorplanning.linear_ordering import linear_ordering, draw_linear_netlist_clean
from sequence_pair_sa import simulated_annealing_sp, plot_sp_sa_results

blocks = ['a', 'b', 'c', 'd', 'e']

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

# Step 1: Initial placement via Cluster Growth
history = cluster_growth_2d(block_dimensions, order, seed_orientation=(2, 3))

plot_growth_steps(history)

# Step 2: Sequence Pair Simulated Annealing
best_state, cost_trace, best_trace = simulated_annealing_sp(
    initial_history=history,
    block_dimensions=block_dimensions,
    nets=nets,
    initial_temp=80.0,
    final_temp=0.05,
    cooling_rate=0.94,
    moves_per_temp=30,
    alpha=0.7,
    beta=0.3,
)

print("Initial Area:", history[-1][4])
print("Best S+:", best_state["s_plus"])
print("Best S-:", best_state["s_minus"])
print("Best Area:", best_state["area"], f"({best_state['bw']}x{best_state['bh']})")
print("Best HPWL:", round(best_state["hpwl"], 2))
print("Best Placement:", best_state["placed"])

plot_sp_sa_results(history, best_state, nets, cost_trace, best_trace)
