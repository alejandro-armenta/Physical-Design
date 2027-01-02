from chip.cutlines_vertical import cut_lines_vertical

from chip.cutlines_horizontal import cut_lines_horizontal

# blocks tiene muchos pines

# 1 - N

# nets tiene muchos pines

# i pin tiene muchas nets

# N - M


class chip_data:

    blocks = {
        "a": (0.2, 5.1, 0.8, 1.7),
        "b": (0.2, 1.2, 0.8, 1.7),
        "c": (2.1, 6.0, 1.8, 0.7),
        "d": (2.1, 3.2, 1.8, 0.7),
        "e": (3.1, 0.2, 1.8, 0.7),
        "f": (5.0, 2.2, 0.7, 2.7),
    }

    # esta es una que yo no necesito
    pin_label_offsets = {
        "a1": (0.35, 0.25),
        "b1": (0.35, -0.35),
        "c1": (0.35, -0.35),
        "d1": (-0.35, 0.35),
        "d2": (-0.35, -0.35),
        "e1": (-0.35, 0.35),
        "f1": (-0.35, 0.35),
        "f2": (-0.35, -0.35),
    }

    pins = {
        # N1
        "a1": (1, 6),
        "b1": (1, 2),
        "d2": (3, 3),

        # N2
        "c1": (3, 6),
        "d1": (3, 4),
        "f1": (5, 4),

        # N3
        "e1": (4, 1),
        "f2": (5, 3)
    }

    nets = {
        "N1": ["a1", "b1", "d2"],
        "N2": ["c1", "d1", "f1"],
        "N3": ["e1", "f2"]
    }

    # this represent routing priority
    weights = {
        "N1": 2,
        "N2": 4,
        "N3": 1
    }

    v_cutlines = {
        "v1": 2.0,
        "v2": 4.2
    }

    h_cutlines = {
        "h1": 2.5,
        "h2": 5.0
    }

    elbow_styles = {
        ('b1', 'd2'): 'hv',
        ('e1', 'f2'): 'vh',
    }

    def __init__(self):

        self.local_h_cuts = cut_lines_horizontal()

        self.local_v_cuts = cut_lines_vertical()

        print(self.local_h_cuts)

        print()

        print(self.local_v_cuts)
