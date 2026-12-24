import matplotlib.pyplot as plt
import matplotlib.patches as patches
from collections import deque
import heapq


class floorplan2sequence():

    def __topological_sort(self, adj):

        in_degree = {i: 0.0 for i in adj}

        for u in adj:
            for v in adj[u]:
                in_degree[v] += 1

        heap = [i for i, j in in_degree.items() if j == 0]

        heapq.heapify(heap)

        order = []

        while heap:

            a = heapq.heappop(heap)

            order.append(a)

            for v in adj[a]:

                in_degree[v] -= 1

                if in_degree[v] == 0:
                    heapq.heappush(heap, v)

        return order

    def __graphs_to_sequence_pair(self, hcg, vcg):

        blocks = [i for i in hcg if i not in {'s', 't'}]

        graph_plus = {i: set() for i in blocks}
        graph_minus = {i: set() for i in blocks}

        for u in blocks:
            for v in hcg[u]:
                if v in {'s', 't'}:
                    continue
                graph_plus[u].add(v)
                graph_minus[u].add(v)

        for u in blocks:
            for v in vcg[u]:
                if v in {'s', 't'}:
                    continue
                graph_plus[v].add(u)
                graph_minus[u].add(v)

        a = self.__topological_sort(graph_plus)

        b = self.__topological_sort(graph_minus)

        # [a,b,c,d,e]

        return a, b

    def __remove_transitive_edges(self, adj):

        reduced = {i: set()for i in adj}

        for cell, cells_connected_to_cell in adj.items():

            for other_cell in cells_connected_to_cell:

                is_redundant = False

                queue = deque(u for u in cells_connected_to_cell if u != other_cell)

                visited = set()

                while queue:

                    a = queue.popleft()

                    if a == other_cell:
                        is_redundant = True
                        break

                    if a not in visited:
                        visited.add(a)
                        queue.extend(adj[a])

                if not is_redundant:
                    reduced[cell].add(other_cell)

        return reduced

    def __build_constraint_graphs(self, blocks):

        nodes = list(blocks.keys()) + ['s', 't']

        hcg = {n: set() for n in nodes}
        vcg = {n: set() for n in nodes}

        for n in blocks:
            hcg['s'].add(n)
            hcg[n].add('t')

            vcg['s'].add(n)
            vcg[n].add('t')

        for a, (x1_a, y1_a, x2_a, y2_a) in blocks.items():
            for b, (x1_b, y1_b, x2_b, y2_b) in blocks.items():

                if a == b:
                    continue

                y_overlap = ((y2_a - y1_b) > 0) and ((y1_a - y2_b) < 0)

                x_overlap = ((x2_a - x1_b) > 0) and ((x1_a - x2_b) < 0)

                if x2_a <= x1_b and y_overlap:
                    hcg[a].add(b)

                if y2_a <= y1_b and x_overlap:
                    vcg[a].add(b)

        reduced_hcg = self.__remove_transitive_edges(hcg)

        reduced_vcg = self.__remove_transitive_edges(vcg)

        return reduced_hcg, reduced_vcg

    def __compute_dag_layout(self, adj, horizontal=True):
        """
        Assigns (x, y) coordinates to each node in a DAG using longest-path layering
        from source 's', without requiring external graph libraries.
        """
        # 1. Calculate in-degrees for topological traversal
        in_degree = {u: 0 for u in adj}
        for u in adj:
            for v in adj[u]:
                in_degree[v] += 1

        # 2. Longest path from 's' determines the layer (rank) of each node
        rank = {u: 0 for u in adj}
        queue = deque([u for u, d in in_degree.items() if d == 0])

        while queue:
            u = queue.popleft()
            for v in adj[u]:
                rank[v] = max(rank[v], rank[u] + 1)
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)

        # 3. Group nodes by rank and spread them evenly along the perpendicular axis
        layers = {}
        for node, r in rank.items():
            layers.setdefault(r, []).append(node)

        pos = {}
        for r, nodes_in_layer in layers.items():
            nodes_in_layer.sort()
            count = len(nodes_in_layer)
            for idx, node in enumerate(nodes_in_layer):
                # Center nodes around 0
                offset = idx - (count - 1) / 2.0
                if horizontal:
                    # Left-to-right flow for HCG
                    pos[node] = (r, -offset)
                else:
                    # Bottom-to-top flow for VCG
                    pos[node] = (offset, r)

        return pos

    def __draw_dag(self, ax, adj, title, horizontal=True):
        pos = self.__compute_dag_layout(adj, horizontal=horizontal)
        node_radius = 0.22

        # Draw directed edges with arrows shortened to stop at node borders
        for u in adj:
            x1, y1 = pos[u]
            for v in adj[u]:
                x2, y2 = pos[v]
                ax.annotate(
                    "",
                    xy=(x2, y2),
                    xytext=(x1, y1),
                    arrowprops=dict(
                        arrowstyle="-|>",
                        color="#333333",
                        lw=1.5,
                        shrinkA=18,
                        shrinkB=18,
                        mutation_scale=14,
                    ),
                    zorder=1,
                )

        # Draw nodes
        for node, (x, y) in pos.items():
            color = "#FFE082" if node in ("s", "t") else "#90CAF9"
            circle = plt.Circle(
                (x, y),
                node_radius,
                facecolor=color,
                edgecolor="#1E3A5F",
                lw=1.5,
                zorder=2,
            )
            ax.add_patch(circle)
            ax.text(
                x,
                y,
                node,
                ha="center",
                va="center",
                fontsize=11,
                fontweight="bold",
                zorder=3,
            )

        # Adjust view limits with padding
        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        ax.set_xlim(min(xs) - 0.6, max(xs) + 0.6)
        ax.set_ylim(min(ys) - 0.6, max(ys) + 0.6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=12, fontweight="bold", pad=10)

    def __plot_floorplan_and_graphs(self, blocks, hcg, vcg, image_name):
        fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))

        # --- Panel 1: Floorplan ---
        ax_fp = axes[0]
        colors = ["#A5D6A7", "#90CAF9", "#FFCC80", "#CE93D8", "#80DEEA", "#EF9A9A"]
        max_x, max_y = 0, 0

        for idx, (name, (x1, y1, x2, y2)) in enumerate(blocks.items()):
            w, h = x2 - x1, y2 - y1
            max_x = max(max_x, x2)
            max_y = max(max_y, y2)

            rect = patches.Rectangle(
                (x1, y1),
                w,
                h,
                linewidth=2,
                edgecolor="#222222",
                facecolor=colors[idx % len(colors)],
            )
            ax_fp.add_patch(rect)
            ax_fp.text(
                x1 + w / 2,
                y1 + h / 2,
                name,
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
            )

        ax_fp.set_xlim(0, max_x)
        ax_fp.set_ylim(0, max_y)
        ax_fp.set_xticks(range(max_x + 1))
        ax_fp.set_yticks(range(max_y + 1))
        ax_fp.grid(True, linestyle="--", alpha=0.4)
        ax_fp.set_aspect("equal")
        ax_fp.set_title("Floorplan", fontsize=12, fontweight="bold", pad=10)

        # --- Panel 2: HCG (Left-to-Right) ---
        self.__draw_dag(axes[1], hcg, "Horizontal Constraint Graph (HCG)", horizontal=True)

        # --- Panel 3: VCG (Bottom-to-Top) ---
        self.__draw_dag(axes[2], vcg, "Vertical Constraint Graph (VCG)", horizontal=False)

        plt.tight_layout()
        plt.savefig(image_name)

    def __build_floorplan(self, placed):

        a = {block: (x, y, x+w, y+h) for block, (x, y, w, h) in placed.items()}

        return a

    def get_sequence(self, placed, image_name):

        floorplan = self.__build_floorplan(placed)

        reduced_hcg, reduced_vcg = self.__build_constraint_graphs(floorplan)

        self.__plot_floorplan_and_graphs(floorplan, reduced_hcg, reduced_vcg, image_name)

        graph_plus, graph_minus = self.__graphs_to_sequence_pair(reduced_hcg, reduced_vcg)

        return graph_plus, graph_minus
