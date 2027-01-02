from chip.chip_data import chip_data

from chip.wirelength_calculator import wirelength_calculator

from chip.cutsize_calculator import cutsize_calculator

from chip.plot_chip import plot_chip

from chip.wire_congestion import wire_congestion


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

        self.compute_wire_density(segments, capacity=3)

        print(segments)
