"""Day-4 Design Challenge: Belief-state search under partial observability.

Scenario:
    After a power fault disables the robot's ward-door barcode scanner, the
    robot wakes up uncertain about which of k junctions (B0 subset of V) it
    currently occupies. It must reliably navigate to the docking station
    (node 0) from every possible starting junction.

Two strategies are implemented and benchmarked for k in {2, 4, 8}:
1. Conformant (Sensorless) Belief-State BFS: searches directly over belief
   subsets B in 2^V using deterministic cardinal actions (N, S, E, W).
2. Local-Sensor Belief-State Search: uses still-functioning local sensors
   (hospital wing quadrant beacon + open-corridor degree) to partition B0
   into smaller observation classes before planning a conformant sub-plan
   for each class.

Author: Sabarinath (192524331)
Course: CSA1705 - Artificial Intelligence
"""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
import random
import time
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

DEFAULT_SEED: int = 192524331
ACTION_DELTAS: Dict[str, Tuple[int, int]] = {
    "N": (-1, 0),
    "S": (1, 0),
    "E": (0, 1),
    "W": (0, -1),
}


@dataclass
class BeliefSearchResult:
    """Performance record for a Day-4 belief-state search run."""

    k: int
    strategy: str
    found: bool
    plan_length: int
    belief_states_generated: int
    belief_states_expanded: int
    observation_groups: int
    elapsed_seconds: float
    sample_plan: Dict[str, List[str]]

    def to_dict(self) -> Dict[str, object]:
        return {
            "k": self.k,
            "strategy": self.strategy,
            "found": self.found,
            "plan_length": self.plan_length,
            "belief_states_generated": self.belief_states_generated,
            "belief_states_expanded": self.belief_states_expanded,
            "observation_groups": self.observation_groups,
            "elapsed_seconds": round(self.elapsed_seconds, 6),
            "sample_plan": self.sample_plan,
        }


class HospitalWardGrid:
    """A 6x6 hospital ward layout (36 junctions) with interior corridor walls.

    Moving into an exterior wall or interior partition deterministically leaves
    the robot in place (wall-bump semantics), enabling conformant localization.
    """

    def __init__(self, rows: int = 6, cols: int = 6, dock: int = 0) -> None:
        self.rows = rows
        self.cols = cols
        self.num_nodes = rows * cols
        self.dock = dock

        # Interior partitions represented as undirected blocked cell pairs.
        # Carefully placed to create varied corridor degrees while keeping
        # all 36 junctions connected to the docking station at (0, 0).
        blocked_coords = [
            ((0, 1), (1, 1)),
            ((0, 3), (0, 4)),
            ((1, 2), (1, 3)),
            ((1, 4), (2, 4)),
            ((2, 0), (2, 1)),
            ((2, 2), (3, 2)),
            ((2, 5), (3, 5)),
            ((3, 1), (3, 2)),
            ((3, 3), (4, 3)),
            ((4, 0), (5, 0)),
            ((4, 1), (4, 2)),
            ((4, 4), (4, 5)),
            ((5, 2), (5, 3)),
        ]
        self._blocked: Set[Tuple[int, int]] = set()
        for a, b in blocked_coords:
            u = self.node_id(*a)
            v = self.node_id(*b)
            self._blocked.add((u, v))
            self._blocked.add((v, u))

        # Precompute deterministic transition table: table[action][state] -> next_state
        self.transitions: Dict[str, List[int]] = {}
        for action, (dr, dc) in ACTION_DELTAS.items():
            nxt = [0] * self.num_nodes
            for r in range(rows):
                for c in range(cols):
                    u = self.node_id(r, c)
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        v = self.node_id(nr, nc)
                        nxt[u] = u if (u, v) in self._blocked else v
                    else:
                        nxt[u] = u
            self.transitions[action] = nxt

        # Precompute local sensor signature: (wing_quadrant, open_corridor_degree)
        self.sensor_reading: List[Tuple[int, int]] = []
        for r in range(rows):
            for c in range(cols):
                u = self.node_id(r, c)
                degree = 0
                for action in ACTION_DELTAS:
                    if self.transitions[action][u] != u:
                        degree += 1
                quadrant = (0 if r < rows // 2 else 2) + (0 if c < cols // 2 else 1)
                self.sensor_reading.append((quadrant, degree))

    def node_id(self, r: int, c: int) -> int:
        return r * self.cols + c

    def coords(self, node: int) -> Tuple[int, int]:
        return divmod(node, self.cols)

    def apply_action_belief(
        self, belief: FrozenSet[int], action: str
    ) -> FrozenSet[int]:
        table = self.transitions[action]
        return frozenset(table[s] for s in belief)

    def simulate_plan(self, start: int, actions: List[str]) -> int:
        state = start
        for action in actions:
            state = self.transitions[action][state]
        return state

    def sample_initial_belief(
        self, k: int, seed: int = DEFAULT_SEED
    ) -> FrozenSet[int]:
        """Deterministically sample ``k`` distinct non-dock starting junctions."""
        rng = random.Random(seed + k * 97)
        candidates = [n for n in range(self.num_nodes) if n != self.dock]
        if k > len(candidates):
            raise ValueError(f"k={k} exceeds available junctions ({len(candidates)}).")
        return frozenset(rng.sample(candidates, k))

    def is_fully_connected(self) -> bool:
        seen = {self.dock}
        q: deque[int] = deque([self.dock])
        while q:
            u = q.popleft()
            for action in ACTION_DELTAS:
                v = self.transitions[action][u]
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        return len(seen) == self.num_nodes


def _conformant_bfs(
    grid: HospitalWardGrid,
    initial_belief: FrozenSet[int],
    max_expansions: int = 500_000,
) -> Tuple[bool, List[str], int, int]:
    """Core conformant BFS mapping a belief set to ``{grid.dock}``."""
    goal_belief: FrozenSet[int] = frozenset([grid.dock])
    if initial_belief == goal_belief:
        return True, [], 1, 0

    frontier: deque[FrozenSet[int]] = deque([initial_belief])
    visited: Set[FrozenSet[int]] = {initial_belief}
    parent: Dict[FrozenSet[int], Optional[Tuple[FrozenSet[int], str]]] = {
        initial_belief: None
    }

    generated = 1
    expanded = 0

    while frontier and expanded < max_expansions:
        curr = frontier.popleft()
        expanded += 1

        for action in ("N", "S", "E", "W"):
            nxt = grid.apply_action_belief(curr, action)
            if nxt in visited:
                continue
            visited.add(nxt)
            parent[nxt] = (curr, action)
            generated += 1

            if nxt == goal_belief:
                actions: List[str] = []
                node: Optional[FrozenSet[int]] = nxt
                while node is not None and parent[node] is not None:
                    prev_belief, step_action = parent[node]  # type: ignore[misc]
                    actions.append(step_action)
                    node = prev_belief
                actions.reverse()
                return True, actions, generated, expanded

            frontier.append(nxt)

    return False, [], generated, expanded


def sensorless_belief_bfs(
    grid: HospitalWardGrid,
    initial_belief: FrozenSet[int],
    max_expansions: int = 500_000,
) -> BeliefSearchResult:
    """Solve Day-4 localization and docking with zero sensor input."""
    t0 = time.perf_counter()
    found, plan, gen, exp = _conformant_bfs(
        grid, initial_belief, max_expansions=max_expansions
    )
    elapsed = time.perf_counter() - t0
    return BeliefSearchResult(
        k=len(initial_belief),
        strategy="Sensorless (Conformant)",
        found=found,
        plan_length=len(plan) if found else -1,
        belief_states_generated=gen,
        belief_states_expanded=exp,
        observation_groups=1,
        elapsed_seconds=elapsed,
        sample_plan={"all": plan},
    )


def local_sensor_belief_bfs(
    grid: HospitalWardGrid,
    initial_belief: FrozenSet[int],
    max_expansions: int = 500_000,
) -> BeliefSearchResult:
    """Partition B0 using local (quadrant, degree) sensor readings first,
    then run conformant BFS independently on each smaller observation class.
    """
    t0 = time.perf_counter()
    buckets: Dict[Tuple[int, int], List[int]] = defaultdict(list)
    for state in sorted(initial_belief):
        buckets[grid.sensor_reading[state]].append(state)

    all_found = True
    total_gen = 0
    total_exp = 0
    max_plan_len = 0
    subplans: Dict[str, List[str]] = {}

    for obs in sorted(buckets):
        sub_belief = frozenset(buckets[obs])
        ok, plan, gen, exp = _conformant_bfs(
            grid, sub_belief, max_expansions=max_expansions
        )
        total_gen += gen
        total_exp += exp
        if not ok:
            all_found = False
        else:
            if len(plan) > max_plan_len:
                max_plan_len = len(plan)
        label = f"Q{obs[0]}_deg{obs[1]}"
        subplans[label] = plan

    elapsed = time.perf_counter() - t0
    return BeliefSearchResult(
        k=len(initial_belief),
        strategy="Local-Sensor + Belief",
        found=all_found,
        plan_length=max_plan_len if all_found else -1,
        belief_states_generated=total_gen,
        belief_states_expanded=total_exp,
        observation_groups=len(buckets),
        elapsed_seconds=elapsed,
        sample_plan=subplans,
    )


def run_day4_experiments(
    ks: Tuple[int, ...] = (2, 4, 8), seed: int = DEFAULT_SEED
) -> List[Dict[str, object]]:
    """Evaluate both Day-4 belief-state strategies across all requested k values."""
    grid = HospitalWardGrid()
    if not grid.is_fully_connected():
        raise RuntimeError("HospitalWardGrid has disconnected junctions.")

    records: List[Dict[str, object]] = []
    for k in ks:
        b0 = grid.sample_initial_belief(k, seed=seed)
        res_sensorless = sensorless_belief_bfs(grid, b0)
        res_sensed = local_sensor_belief_bfs(grid, b0)
        records.append(
            {
                "k": k,
                "initial_belief": sorted(b0),
                "sensorless": res_sensorless.to_dict(),
                "local_sensor": res_sensed.to_dict(),
            }
        )
    return records
