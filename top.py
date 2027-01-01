from chip import chip

import pandas as pd

a = chip()

a = [
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6"
]


b = pd.DataFrame(
    [
        [0, (0, 0)],
    ],
    [
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6"
    ],
    [
        "vertical_position",
        "horizontal_range"
    ]
)

c = pd.DataFrame(
    [
        [0, (0, 0)],
    ],
    [
        "v1",
        "v2",
        "v3",
        "v4",
        "v5",
        "v6"
    ],
    [
        "horizontal_position",
        "vertical_range"
    ]
)


print(b)
print(c)
