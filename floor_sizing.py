
# find the minimum area floorplan F using both horizontal and vertical composition
# and its corresponding slicing tree

class Block():

    def __init__(self, name, orientations):
        # store as w h sorted by increasing width

        a = [(w, h, {name: (w, h)}) for w, h in orientations]
        # print(a)

        self._prune(a)

    # no tiene el self
    @staticmethod
    def _prune(points):
        print(points)
        # self._prune()


a = Block("a", [(1, 3), (3, 1)])

# b = Block("b", [(2, 2), (4, 1)])
