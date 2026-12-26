class sa_state:

    def __init__(self, sp, sm, orient, placed, bw, bh, area, hpwl, cost):
        self.state = {
            "s_plus": sp.copy(),
            "s_minus": sm.copy(),
            "orientations": orient.copy(),
            "placed": placed.copy(),
            "bw": bw,
            "bh": bh,
            "area": area,
            "hpwl": hpwl,
            "cost": cost,
        }

    def get_state(self) -> dict:
        return self.state

    def __getitem__(self, key: str):
        return self.state[key]

    def __setitem__(self, key: str, value):
        self.state[key] = value

    @classmethod
    def from_sequence_pair(
        cls,
        sp: list[str],
        sm: list[str],
        orient: dict[str, tuple[int, int]],
        nets: dict[str, set[str]],
        alpha: float,
        beta: float,
    ) -> sa_state:
        placed, bw, bh, area = pack_sequence_pair(sp, sm, orient)
        cost, hpwl = evaluate_cost(placed, area, nets, alpha, beta)
        return cls(sp, sm, orient, placed, bw, bh, area, hpwl, cost)

    @classmethod
    def from_other_sa_state(cls, other: sa_state) -> sa_state:
        s = other.state
        return cls(
            s["s_plus"],
            s["s_minus"],
            s["orientations"],
            s["placed"],
            s["bw"],
            s["bh"],
            s["area"],
            s["hpwl"],
            s["cost"],
        )


def simulated_annealing_sp(
    history,
    block_dimensions,
    nets,
    initial_temp=80.0,
    final_temp=0.05,
    cooling_rate=0.94,
    moves_per_temperature=30,
    alpha=0.7,
    beta=0.3,
    seed=42,
):
    random.seed(seed)

    init = history[-1][1]
    init_sp, init_sm = placed_to_sequence_pair(init, "first.png")
    init_orient = {block: (w, h) for block, (x, y, w, h) in init.items()}

    curr_state = sa_state.from_sequence_pair(
        init_sp, init_sm, init_orient, nets, alpha, beta
    )
    best_state = sa_state.from_other_sa_state(curr_state)

    cost_trace = [curr_state["cost"]]
    best_trace = [best_state["cost"]]

    temp = initial_temp

    while temp > final_temp:
        for _ in range(moves_per_temperature):
            cand_sp, cand_sm, cand_orient = perturb_sequence_pair(
                curr_state["s_plus"],
                curr_state["s_minus"],
                curr_state["orientations"],
                block_dimensions,
            )

            cand_state = sa_state.from_sequence_pair(
                cand_sp, cand_sm, cand_orient, nets, alpha, beta
            )

            delta = cand_state["cost"] - curr_state["cost"]

            if delta <= 0 or random.random() < math.exp(-delta / temp):
                curr_state = cand_state

                if curr_state["cost"] < best_state["cost"]:
                    best_state = sa_state.from_other_sa_state(curr_state)

            cost_trace.append(curr_state["cost"])
            best_trace.append(best_state["cost"])

        temp *= cooling_rate

    return best_state.get_state(), cost_trace, best_trace
