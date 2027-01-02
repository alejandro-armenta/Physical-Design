import pandas as pd


class cut_lines_horizontal():

    def __init__(self):

        index = pd.MultiIndex.from_tuples(
            [
                ("hline1", "h1"),
                ("hline1", "h2"),
                ("hline1", "h3"),
                ("hline2", "h4"),
                ("hline2", "h5"),
                ("hline2", "h6"),
            ],
            names=["line", "segments"]
        )

        self.data = pd.DataFrame(
            [
                # estos son otra linea horizontal

                [2.5, -0.2, 2.0],
                [2.5, 2.0, 4.2],
                [2.5, 4.2, 6.2],

                # estos son otra linea horizontal

                [5.0, -0.2, 2.0],
                [5.0, 2.0, 4.2],
                [5.0, 4.2, 6.2],
            ],
            index,
            [
                "y",
                "x_start",
                "x_end"
            ]
        )

    def __str__(self):
        return f"{self.data}"
