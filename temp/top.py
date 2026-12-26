from simulated_annealing import simulated_annealing_sp, plot_sp_sa_results
from cluster_growth import cluster_growth_2d, plot_growth_steps
from linear_ordering import linear_ordering, draw_linear_netlist_clean
from pin_assignment import assign_pins_concentric_circles, plot_concentric_pin_assignment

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

order = linear_ordering(blocks, nets, start_block='a')
history = cluster_growth_2d(block_dimensions, order, seed_orientation=(2, 3))

best_state, cost_trace, best_trace = simulated_annealing_sp(
    history, block_dimensions, nets,
    initial_temp=80.0, final_temp=0.05, cooling_rate=0.94,
    moves_per_temp=30, alpha=0.7, beta=0.3
)

plot_sp_sa_results(history, best_state, nets, cost_trace, best_trace)

# Run Concentric Circle Pin Assignment on the optimized floorplan
pin_assignments = assign_pins_concentric_circles(best_state["placed"], nets)
plot_concentric_pin_assignment(best_state, nets, pin_assignments, filename="pin_assignment.png")
