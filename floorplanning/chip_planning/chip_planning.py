from chip_planning.floorplanning.simulated_annealing import simulated_annealing_sp, plot_sp_sa_results
from chip_planning.floorplanning.cluster_growth import cluster_growth_2d, plot_growth_steps
from chip_planning.floorplanning.linear_ordering import linear_ordering, draw_linear_netlist_clean
from chip_planning.algorithms.pins import assign_pins_concentric_circles


def plan_chip(blocks, nets, block_dimensions):

    order = linear_ordering(blocks, nets, start_block='a')

    history = cluster_growth_2d(block_dimensions, order, seed_orientation=(2, 3))

    best_state, cost_trace, best_trace = simulated_annealing_sp(history, block_dimensions, nets, initial_temp=80.0,
                                                                final_temp=0.05, cooling_rate=0.94, moves_per_temperature=30, alpha=0.7, beta=0.3)

    plot_sp_sa_results(history, best_state, nets, cost_trace, best_trace)

    assign_pins_concentric_circles(best_state["placed"], nets)
