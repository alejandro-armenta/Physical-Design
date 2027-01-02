import pandas as pd


class cut_lines_vertical():

    def __init__(self):

        index = pd.MultiIndex.from_tuples(
            [
                ("vline1", "v1"),
                ("vline1", "v2"),
                ("vline1", "v3"),
                ("vline2", "v4"),
                ("vline2", "v5"),
                ("vline2", "v6"),
            ],
            names=["line", "segments"]
        )

        self.data = pd.DataFrame(
            [
                # estos son otra linea vertical

                [2.0, -0.2, 2.5],
                [2.0, 2.5, 5.0],
                [2.0, 5.0, 7.2],

                # estos son otra linea vertical

                [4.2, -0.2, 2.5],
                [4.2, 2.5, 5.0],
                [4.2, 5.0, 7.2],

            ],
            index,
            [
                "x",
                "y_start",
                "y_end"
            ]
        )

    def __str__(self):
        return f"{self.data}"
