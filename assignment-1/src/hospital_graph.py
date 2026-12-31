"""Deterministic hospital floor-graph generator for CSA1705 Assignment 1.

Author: Sabarinath (192524331)
Course: CSA1705 - Artificial Intelligence
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import math
import random
from typing import Dict, List, Tuple

MIN_EDGE_COST: int = 6
DEFAULT_SEED: int = 192524331


@dataclass(frozen=True)
class GraphMetadata:
    """Summary statistics describing a generated hospital map."""

    num_nodes: int
    reachable_nodes: int
    isolated_node: int
    num_undirected_edges: int
    cross_corridor_edges: int
    branching_factor: int
    min_edge_cost: int
    max_edge_cost: int
    seed: int
    tree_max_depth: int


class HospitalFloorGraph:
    """Weighted undirected hospital navigation graph.

    Node ``0`` represents the Central Pharmacy (initial state).
    Nodes ``0 .. num_nodes - 2`` form a connected hospital floorplan built
    from a balanced k-ary corridor tree augmented with cross-corridor loops.
    Node ``num_nodes - 1`` is intentionally isolated (unreachable ward) to
    support deterministic failure-case testing at every graph scale.
    """

    def __init__(
        self,
        num_nodes: int,
        branching_factor: int = 3,
        cross_edge_ratio: float = 0.06,
        seed: int = DEFAULT_SEED,
        max_shortcut_span: int = 36,
    ) -> None:
        if num_nodes < 2:
            raise ValueError("num_nodes must be at least 2 (start + isolated ward).")
        if branching_factor < 2:
            raise ValueError("branching_factor must be at least 2.")
        if not (0.0 <= cross_edge_ratio <= 1.0):
            raise ValueError("cross_edge_ratio must be in [0.0, 1.0].")

        self.num_nodes = num_nodes
        self.start_node = 0
        self.isolated_node = num_nodes - 1
        self.reachable_limit = num_nodes - 1
        self.branching_factor = branching_factor
        self.seed = seed

        rng = random.Random(seed + num_nodes)
        adj: List[List[Tuple[int, int]]] = [[] for _ in range(num_nodes)]

        min_cost = 10**9
        max_cost = 0
        edge_count = 0

        # Build the connected corridor & lift backbone (nodes 0 .. num_nodes - 2).
        for node in range(1, self.reachable_limit):
            parent = (node - 1) // branching_factor
            if node % 7 == 0:
                # Vertical lift shaft between wings/floors (heavier travel time)
                weight = rng.randint(18, 42)
            elif node <= branching_factor + branching_factor**2:
                # Main atrium spine corridors near Central Pharmacy
                weight = rng.randint(10, 24)
            else:
                # Standard ward corridors
                weight = rng.randint(MIN_EDGE_COST, 20)

            adj[parent].append((node, weight))
            adj[node].append((parent, weight))
            edge_count += 1
            if weight < min_cost:
                min_cost = weight
            if weight > max_cost:
                max_cost = weight

        # Add deterministic cross-corridor shortcuts to introduce cycles and
        # competing routes with distinct travel times vs. hop counts.
        target_cross = int(self.reachable_limit * cross_edge_ratio)
        added_cross = 0
        max_attempts = max(100, target_cross * 4)
        attempts = 0
        if self.reachable_limit > 3:
            while added_cross < target_cross and attempts < max_attempts:
                attempts += 1
                u = rng.randint(1, self.reachable_limit - 3)
                span = min(max_shortcut_span, self.reachable_limit - 1 - u)
                if span < 2:
                    continue
                v = u + rng.randint(2, span)
                if any(nbr == v for nbr, _ in adj[u]):
                    continue
                # Shortcuts can be fast service passages or slower busy wings.
                weight = rng.randint(MIN_EDGE_COST, 32)
                adj[u].append((v, weight))
                adj[v].append((u, weight))
                edge_count += 1
                added_cross += 1
                if weight < min_cost:
                    min_cost = weight
                if weight > max_cost:
                    max_cost = weight

        if edge_count == 0:
            min_cost = 0

        self.adj: List[List[Tuple[int, int]]] = adj
        self.tree_max_depth = self._compute_tree_depth(
            self.reachable_limit, branching_factor
        )
        self.metadata = GraphMetadata(
            num_nodes=num_nodes,
            reachable_nodes=self.reachable_limit,
            isolated_node=self.isolated_node,
            num_undirected_edges=edge_count,
            cross_corridor_edges=added_cross,
            branching_factor=branching_factor,
            min_edge_cost=min_cost,
            max_edge_cost=max_cost,
            seed=seed,
            tree_max_depth=self.tree_max_depth,
        )

    @staticmethod
    def _compute_tree_depth(usable_nodes: int, b: int) -> int:
        if usable_nodes <= 1:
            return 0
        depth = 0
        last_index = 0
        layer_size = 1
        while last_index < usable_nodes - 1:
            layer_size *= b
            last_index += layer_size
            depth += 1
        return depth

    def neighbors(self, node: int) -> List[Tuple[int, int]]:
        """Return adjacent ``(neighbor_id, travel_time_seconds)`` pairs."""
        return self.adj[node]

    def edge_weight(self, u: int, v: int) -> int:
        """Return travel-time weight for edge ``(u, v)``."""
        for nbr, w in self.adj[u]:
            if nbr == v:
                return w
        raise ValueError(f"Edge ({u}, {v}) does not exist in hospital graph.")

    def path_cost(self, path: List[int]) -> int:
        """Sum exact travel-time weights along a valid node sequence."""
        if not path:
            return -1
        total = 0
        for i in range(len(path) - 1):
            total += self.edge_weight(path[i], path[i + 1])
        return total

    def select_goal_at_depth(self, fraction_in_layer: float = 0.45) -> Tuple[int, int]:
        """Deterministically pick a goal ward near the deepest floor layer.

        Returns ``(goal_node, exact_min_hop_depth)`` verified via a single
        level-order pass starting from node ``0``.
        """
        dist: Dict[int, int] = {self.start_node: 0}
        queue: deque[int] = deque([self.start_node])
        max_d = 0
        deep_layer: List[int] = [self.start_node]

        while queue:
            u = queue.popleft()
            du = dist[u]
            for v, _ in self.adj[u]:
                if v not in dist:
                    dv = du + 1
                    dist[v] = dv
                    queue.append(v)
                    if dv > max_d:
                        max_d = dv
                        deep_layer = [v]
                    elif dv == max_d:
                        deep_layer.append(v)

        deep_layer.sort()
        idx = min(
            len(deep_layer) - 1,
            max(0, int(math.floor(len(deep_layer) * fraction_in_layer))),
        )
        return deep_layer[idx], max_d

    def select_goal_at_exact_depth(
        self, target_depth: int, fraction_in_layer: float = 0.45
    ) -> Tuple[int, int]:
        """Deterministically choose a reachable ward at ``target_depth``.

        Falls back to the deepest reachable layer if ``target_depth`` exceeds
        the graph eccentricity from node ``0``.
        """
        dist: Dict[int, int] = {self.start_node: 0}
        queue: deque[int] = deque([self.start_node])
        target_nodes: List[int] = []
        last_depth = 0
        last_layer: List[int] = [self.start_node]

        while queue:
            u = queue.popleft()
            du = dist[u]
            if du > target_depth:
                break
            if du == target_depth:
                target_nodes.append(u)
                continue
            for v, _ in self.adj[u]:
                if v not in dist:
                    dv = du + 1
                    dist[v] = dv
                    queue.append(v)
                    if dv > last_depth:
                        last_depth = dv
                        last_layer = [v]
                    elif dv == last_depth:
                        last_layer.append(v)

        if target_nodes:
            target_nodes.sort()
            idx = min(
                len(target_nodes) - 1,
                max(0, int(math.floor(len(target_nodes) * fraction_in_layer))),
            )
            return target_nodes[idx], target_depth

        last_layer.sort()
        idx = min(
            len(last_layer) - 1,
            max(0, int(math.floor(len(last_layer) * fraction_in_layer))),
        )
        return last_layer[idx], last_depth
