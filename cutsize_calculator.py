class cutsize_calculator():

    def compute_cut_sizes(self, all_edges):
        """
        los cuts se cuentan en base a la linea

        cuantos cuts tiene una linea
        """

        vertical_cuts = {name: 0 for name in self.v_cutlines}
        horizontal_cuts = {name: 0 for name in self.h_cutlines}

        for net, edges in all_edges.items():

            for pin1, pin2, dist_manhattan in edges:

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
