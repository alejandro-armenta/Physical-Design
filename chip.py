from chip_data import chip_data

from wirelength_calculator import wirelength_calculator

from cutsize_calculator import cutsize_calculator

from plot_chip import plot_chip

from wire_congestion import wire_congestion


class chip(
        chip_data,
        wirelength_calculator,
        cutsize_calculator,
        plot_chip,
        wire_congestion
):

    def __init__(self):

        super().__init__()

        total_length, edges = self.total_weighted_wirelength()

        segments = self.extend_segments_to_only_rect_segments(edges)

        print(segments)
