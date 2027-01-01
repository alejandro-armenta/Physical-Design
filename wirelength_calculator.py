
class wirelength_calculator():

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
