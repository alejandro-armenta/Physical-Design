
# find the minimum area floorplan F using both horizontal and vertical composition
# and its corresponding slicing tree

class Block():

    def __init__(self, name, orientations):
        self.name = name

        a = [(w, h, {name: (w, h)}) for w, h in orientations]

        self.points = self._prune(a)

    # no tiene el self, es un metodo estatico interno para su data

    @staticmethod
    def _prune(points):

        # print(points)

        # these are the sort ordering by width first then by height ascending both solo si hay colision se llama a height ordering

        points.sort(key=lambda p: (p[0], p[1]))

        pruned = []

        for w, h, trace in points:
            # print(w, h, trace)
            if not pruned:
                pruned.append((w, h, trace))

            elif w > pruned[-1][0] and h < pruned[-1][1]:
                pruned.append((w, h, trace))

        return pruned


a = Block("a", [(3, 1), (3, 2), (4, 4), (1, 3)])
b = Block("b", [(2, 2), (4, 1)])

print(a.points)
print(b.points)
