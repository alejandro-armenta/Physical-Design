from chip_data import chip_data

from wirelength_calculator import wirelength_calculator

from cutsize_calculator import cutsize_calculator

from plot_chip import plot_chip


class chip(chip_data, wirelength_calculator, cutsize_calculator, plot_chip):

    def __init__(self):

        super().__init__()

        total_length, edges = self.total_weighted_wirelength()

        stats = self.compute_cut_sizes(edges)

        self.plot_rmst_with_cutlines(edges, stats)
