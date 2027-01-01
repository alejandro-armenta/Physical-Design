

class chip_data:

    blocks = {
        "a": (0.2, 5.1, 0.8, 1.7),
        "b": (0.2, 1.2, 0.8, 1.7),
        "c": (2.1, 6.0, 1.8, 0.7),
        "d": (2.1, 3.2, 1.8, 0.7),
        "e": (3.1, 0.2, 1.8, 0.7),
        "f": (5.0, 2.2, 0.7, 2.7),
    }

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

    local_vcuts = {
        "v1": (),
        "v2": 0,
        "v3": 0,
        "v4": 0,
        "v5": 0,
        "v6": 0,
    }

    local_hcuts = {

        "h1": {

            "yloc": 2.5,

            "xloc_range": {
                "from": -0.2,
                "to": 2.0
            },

        },

        "h2": {

            "yloc": 2.5,

            "xloc_range": {
                "from": 2.0,
                "to": 4.2
            },

        },

        "h3": {

            "yloc": 2.5,

            "xloc_range": {
                "from": 4.2,
                "to": 6.2
            },

        },

        "h4": {

            "yloc": 5.0,

            "xloc_range": {
                "from": -0.2,
                "to": 2.0
            },

        },

        "h5": {

            "yloc": 5.0,

            "xloc_range": {
                "from": 2.0,
                "to": 4.2
            },

        },

        "h6": {

            "yloc": 2.5,

            "xloc_range": {
                "from": -0.2,
                "to": 2.0
            },

        },
    }

    elbow_styles = {
        ('b1', 'd2'): 'hv',
        ('e1', 'f2'): 'vh',
    }

    # esos no so ambiguos por eso
