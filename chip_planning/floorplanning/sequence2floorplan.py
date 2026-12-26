
class sequence2floorplan():

    def __compute_lcs_positions(self, s1, s2, weights):

        n = len(s2)

        block_order = {block: i for i, block in enumerate(s2)}

        # tiene tantos zeros como bloques en s2
        lengths = ([0] * n)

        positions = {}

        for block in s1:

            idx = block_order[block]

            # aqui se toma desde lengths idx
            pos = lengths[idx]

            positions[block] = pos

            t_span = pos + weights[block]

            for i in range(idx, n):
                if t_span > lengths[i]:
                    lengths[i] = t_span

        total_span = lengths[-1] if n > 0 else 0

        return positions, total_span

    def pack_sequence_pairs(self, s_plus, s_minus, dimensions):
        """

        converts sequences (S+, S-) and dimensions {block: (width, height)}

        into packed bounding boxes {block: (x1,y1,x2,y2)} and total W H.

        """

        widths = {b: w for b, (w, h) in dimensions.items()}

        heights = {b: h for b, (w, h) in dimensions.items()}

        x_pos, total_w = self.__compute_lcs_positions(s_plus, s_minus, widths)

        y_pos, total_h = self.__compute_lcs_positions(list(reversed(s_plus)), s_minus, heights)

        packed_blocks = {}

        for b in s_plus:

            x1 = x_pos[b]
            y1 = y_pos[b]

            w = dimensions[b][0]
            h = dimensions[b][1]

            packed_blocks[b] = (x1, y1, w, h)

        total_area = total_w * total_h

        return packed_blocks, total_w, total_h, total_area
