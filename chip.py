import matplotlib.patches as patches

import matplotlib.pyplot as plt

import os

# Must be set BEFORE importing matplotlib to avoid the Wayland plugin error
os.environ["QT_QPA_PLATFORM"] = "xcb"


class chip:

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

    def manhattan_distance(self, tuple1, tuple2):
        """
        esto asume que no hay obstaculos que hagan los cables mas grandes
        """

        return abs(tuple1[0] - tuple2[0]) + abs(tuple1[1] - tuple2[1])

    def compute_rmst(self, pins_to_connect):
        """
        this computes the cables

        computes

        find the shortest possible manhattan distance tree connecting all pins in a single net

        without creating loops

        return the exact pin to pin edges

        """

        if len(pins_to_connect) <= 1:

            return 0, []

        # esta es un string
        visited = {pins_to_connect[0]}

        # esta es una lista
        unvisited = set(pins_to_connect[1:])

        total_length = 0

        mst_edges = []

        # unvisited es un set
        while unvisited:

            best_edge = None
            min_dist = float("inf")

            for u in visited:

                for v in unvisited:

                    visited_pin_coord = self.pins[u]

                    unvisited_pin_coord = self.pins[v]

                    dist = self.manhattan_distance(
                        visited_pin_coord,
                        unvisited_pin_coord
                    )

                    if dist < min_dist:
                        # print("min_dist")
                        min_dist = dist
                        best_edge = (u, v, dist)

            u, v, dist = best_edge

            visited.add(v)
            unvisited.remove(v)

            total_length += dist
            mst_edges.append(best_edge)

        return total_length, mst_edges

    def total_weighted_wirelength(self):

        total_length = 0
        all_edges = {}

        for net, pins_connected_to_net in self.nets.items():
            # edges es una lista de tuples
            rmst_length, edges = self.compute_rmst(pins_connected_to_net)

            weighted_length = rmst_length * self.weights[net]

            total_length += weighted_length

            all_edges[net] = edges

        return total_length, all_edges

    def compute_cut_sizes(self, all_edges):
        """
        los cuts se cuentan en base a la linea

        cuantos cuts tiene una linea
        """

        vertical_cuts = {name: 0 for name in self.v_cutlines}
        horizontal_cuts = {name: 0 for name in self.h_cutlines}

        for net, edges in all_edges.items():

            print(net)

            for pin1, pin2, dist_manhattan in edges:

                print(pin1, pin2, dist_manhattan)

                x1, y1 = self.pins[pin1]
                x2, y2 = self.pins[pin2]

                minx = min(x1, x2)
                miny = min(y1, y2)

                maxx = max(x1, x2)
                maxy = max(y1, y2)

                for name, position_in_x in self.v_cutlines.items():
                    if minx < position_in_x < maxx:
                        # hay un corte
                        vertical_cuts[name] += 1

                for name, position_in_y in self.h_cutlines.items():
                    if miny < position_in_y < maxy:
                        # hay un corte
                        horizontal_cuts[name] += 1

        # esto nomas te dice cuantas veces se corto esa linea
        print(vertical_cuts)
        print(horizontal_cuts)

        # estas calculando estadisticas de los cortes
        total_crossings = sum(vertical_cuts.values()) + sum(horizontal_cuts.values())

        x_p = max(vertical_cuts.values())
        y_p = max(horizontal_cuts.values())

        return {
            "v_cuts": vertical_cuts,
            "h_cuts": horizontal_cuts,
            "X(P)": x_p,
            "Y(P)": y_p,
            "total_crossings": total_crossings
        }

    def plot_rmst_with_cutlines(self, all_edges, cut_stats, grid_size: tuple[int, int] = (6, 7),):
        """Draw the placement grid, blocks, pins, RMST wires, and dashed global cutlines."""
        fig, ax = plt.subplots(figsize=(6.5, 7.5))
        cols, rows = grid_size

        # 1. Background grid
        ax.set_xlim(0, cols)
        ax.set_ylim(0, rows)
        ax.set_xticks(range(cols + 1))
        ax.set_yticks(range(rows + 1))
        ax.grid(True, which="both", color="#888888", linewidth=0.8, zorder=1)
        ax.set_aspect("equal")

        # 2. Blocks (a through f)
        for name, (x, y, w, h) in self.blocks.items():
            rect = patches.Rectangle(
                (x, y), w, h, facecolor="#f4b183", edgecolor="black", linewidth=1.1, zorder=2
            )
            ax.add_patch(rect)
            ax.text(
                x + w / 2,
                y + h / 2,
                f"${name}$",
                ha="center",
                va="center",
                fontsize=13,
                fontweight="bold",
                zorder=3,
            )

        # 3. L-shaped Manhattan RMST wires
        elbow_styles = {("b1", "d2"): "hv", ("e1", "f2"): "hv"}
        for net_name, edges in all_edges.items():
            for u, v, _ in edges:
                x1, y1 = self.pins[u]
                x2, y2 = self.pins[v]
                if x1 == x2 or y1 == y2:
                    ax.plot([x1, x2], [y1, y2], color="#c00000", linewidth=2.5, zorder=4)
                else:
                    mode = elbow_styles.get((u, v), elbow_styles.get((v, u), "hv"))
                    corner = (x2, y1) if mode == "hv" else (x1, y2)
                    ax.plot(
                        [x1, corner[0], x2],
                        [y1, corner[1], y2],
                        color="#c00000",
                        linewidth=2.5,
                        zorder=4,
                    )

        # 4. Dashed global vertical & horizontal cutlines with labels
        for cname, xc in self.v_cutlines.items():
            ax.plot([xc, xc], [-0.35, rows + 0.35], color="black",
                    linestyle="--", linewidth=1.3, clip_on=False, zorder=5)
            ax.text(xc, -0.65, f"${cname[0]}_{cname[1]}$",
                    ha="center", va="center", fontsize=12)

        for cname, yc in self.h_cutlines.items():
            ax.plot([-0.35, cols + 0.35], [yc, yc], color="black",
                    linestyle="--", linewidth=1.3, clip_on=False, zorder=5)
            ax.text(-0.65, yc, f"${cname[0]}_{cname[1]}$",
                    ha="center", va="center", fontsize=12)

        # 5. Pins styled by net
        net_styles = {
            "N1": {"facecolor": "black", "edgecolor": "black"},
            "N2": {"facecolor": "white", "edgecolor": "black"},
            "N3": {"facecolor": "#a6a6a6", "edgecolor": "black"},
        }
        for net_name, pin_list in self.nets.items():
            style = net_styles[net_name]
            for pin in pin_list:
                px, py = self.pins[pin]
                ax.scatter(
                    px, py, s=75, facecolor=style["facecolor"], edgecolor=style["edgecolor"], linewidth=1.1, zorder=6
                )
                dx, dy = self.pin_label_offsets[pin]
                ax.text(px + dx, py + dy, f"${pin[0]}_{pin[1]}$",
                        fontsize=12, ha="center", va="center", zorder=7)

        ax.set_title(
            f"RMST Cut Sizes: Total Crossings = {cut_stats['total_crossings']}, "
            f"$X(P) = {cut_stats['X(P)']}$, $Y(P) = {cut_stats['Y(P)']}$",
            pad=18,
            fontsize=12,
        )
        plt.tight_layout()
        plt.savefig("image.png")
