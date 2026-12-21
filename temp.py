def linear_ordering(
    blocks: list[str], nets: dict[str, set[str]], start_block: str
) -> list[str]:
    """Finds a linear ordering of blocks to minimize net crossings and wirelength."""
    placed = [start_block]
    unplaced = [b for b in blocks if b != start_block]

    def evaluate_block(block: str, placed_set: set[str]):
        new_nets = []
        terminating_nets = []
        continuing_nets = []

        for net_name, net_blocks in nets.items():
            if block not in net_blocks:
                continue

            other_blocks = net_blocks - {block}

            # 1. No other blocks on this net have been placed yet
            if other_blocks.isdisjoint(placed_set):
                new_nets.append(net_name)
            # 2. All other blocks on this net are already placed
            elif other_blocks.issubset(placed_set):
                terminating_nets.append(net_name)
            # 3. Some blocks are placed, and at least one remains unplaced
            else:
                continuing_nets.append(net_name)

        gain = len(terminating_nets) - len(new_nets)
        return gain, new_nets, terminating_nets, continuing_nets

    # Print Iteration 0 (Initial block)
    gain0, new0, term0, cont0 = evaluate_block(start_block, set())
    print(f"Iter 0 | Selected: {start_block} | Gain: {gain0:2d} | New: {new0}")
    print("-" * 65)

    # Iterations 1 to N-1
    iteration = 1
    while unplaced:
        placed_set = set(placed)
        candidates = []

        for block in unplaced:
            gain, new_n, term_n, cont_n = evaluate_block(block, placed_set)
            candidates.append((gain, len(continuing_nets := cont_n), block, new_n, term_n, cont_n))
            print(
                f"Iter {iteration} | Candidate: {block} | Gain: {gain:2d} | "
                f"New: {new_n} | Term: {term_n} | Cont: {cont_n}"
            )

        # Pick the block with the highest gain (tie-breaker: most continuing nets, then alphabetical)
        best = max(candidates, key=lambda item: (item[0], item[1], -ord(item[2])))
        chosen_block = best[2]

        placed.append(chosen_block)
        unplaced.remove(chosen_block)
        print(f"--> Winner: {chosen_block} | Current Order: {placed}\n")
        iteration += 1

    return placed


# --- Example Netlist from the Problem ---
blocks = ["a", "b", "c", "d", "e"]
nets = {
    "N1": {"a", "b"},
    "N2": {"a", "d"},
    "N3": {"a", "c", "e"},
    "N4": {"b", "d"},
    "N5": {"c", "d", "e"},
    "N6": {"d", "e"},
}

final_order = linear_ordering(blocks, nets, start_block="a")
print("Final Linear Ordering:", final_order)
