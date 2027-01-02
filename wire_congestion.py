class wire_congestion():

    def extend_segments_to_only_rect_segments(self, all_edges):
        """

        convert each rmst edge into explicit horizontal and vertical line segments
        based on its chosen l shape bend

        the get_routed_segments function converts each abstract pin to pin rmst edge into explicit horizontal and vertical manhattan line segments based on the chosen l shape bend orientation hv or vh

        """

        # print(all_edges)

        output = {}

        for net, edges_list in all_edges.items():

            # print(net)

            segs = []

            for point1, point2, dist_manhattan in edges_list:

                init_point = self.pins[point1]

                final_point = self.pins[point2]

                if (init_point[0] == final_point[0] or init_point[1] == final_point[1]):

                    # straight edges

                    segs.append((init_point, final_point))

                else:

                    # diagonal edges

                    mode = self.elbow_styles.get(

                        (point1, point2),

                        self.elbow_styles.get(

                            (point2, point1),

                            "hv",

                        ),

                    )

                    # print(point1, point2, mode)

                    corner = None

                    match mode:

                        # horizontal first
                        case "hv":
                            # este tiene el x final pero tiene el y inicial
                            corner = (final_point[0], init_point[1])

                        # vertical first
                        case "vh":
                            corner = (init_point[0], final_point[1])

                    segs.append((init_point, corner))

                    segs.append((corner, final_point))

            output[net] = segs

        # esto se vuelve una extension de los segmentos a pura lineas rectas esos eran diagonales y rectos
        # print(output)

        return output
