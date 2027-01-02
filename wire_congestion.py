class wire_congestion():

    def get_routed_segments(self, all_edges):
        """
        convert each rmst edge into explicit horizontal and vertical line segments
        based on its chosen l shape bend
        """

        # print(all_edges)

        for net, edges_list in all_edges.items():

            print(net)

            for point1, point2, dist_manhattan in edges_list:

                print("\t", point1, point2)

                coords1 = self.pins[point1]

                corrds2 = self.pins[point2]

                print("\t", coords1, corrds2)
