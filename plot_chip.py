import matplotlib.patches as patches

import matplotlib.pyplot as plt

import os

# Must be set BEFORE importing matplotlib to avoid the Wayland plugin error
os.environ["QT_QPA_PLATFORM"] = "xcb"


class plot_chip():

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
