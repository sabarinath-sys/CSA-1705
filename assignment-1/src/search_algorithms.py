"""Three distinct uninformed search algorithms for hospital route planning.

Algorithms implemented:
1. Breadth-First Search (BFS) - Iterative FIFO queue graph search
2. Uniform-Cost Search (UCS) - Iterative binary min-heap priority queue search
3. Iterative Deepening Depth-First Search (IDDFS) - Recursive Depth-Limited
   Search (DLS) with active-path cycle detection

Author: Sabarinath (192524331)
Course: CSA1705 - Artificial Intelligence
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import heapq
import time
from typing import Dict, List, Optional, Set, Tuple

from hospital_graph import HospitalFloorGraph


@dataclass
class SearchResult:
    """Instrumented outcome returned by each search strategy."""

    algorithm: str
    found: bool
    path: List[int]
    depth: int
    cost: int
    nodes_generated: int
    nodes_expanded: int
    basic_ops: int
    max_frontier: int
    elapsed_seconds: float

    def to_summary_dict(self) -> Dict[str, object]:
        return {
            "algorithm": self.algorithm,
            "found": self.found,
            "depth": self.depth,
            "cost": self.cost,
            "nodes_generated": self.nodes_generated,
            "nodes_expanded": self.nodes_expanded,
            "basic_ops": self.basic_ops,
            "max_frontier": self.max_frontier,
            "elapsed_seconds": round(self.elapsed_seconds, 6),
        }


def _reconstruct_route(
    parent: Dict[int, Optional[int]], target: int
) -> List[int]:
    """Trace parent pointers back to the start vertex."""
    route: List[int] = []
    cur: Optional[int] = target
    while cur is not None:
        route.append(cur)
        cur = parent[cur]
    route.reverse()
    return route


def breadth_first_search(
    graph: HospitalFloorGraph, start: int, goal: int
) -> SearchResult:
    """Iterative FIFO-queue BFS with early goal test on generation.

    Basic operation: checking whether a generated neighbor is already in
    ``explored`` (``if neighbor not in explored``) before enqueueing it.
    """
    t0 = time.perf_counter()

    if start == goal:
        return SearchResult(
            algorithm="BFS",
            found=True,
            path=[start],
            depth=0,
            cost=0,
            nodes_generated=1,
            nodes_expanded=0,
            basic_ops=0,
            max_frontier=1,
            elapsed_seconds=time.perf_counter() - t0,
        )

    frontier: deque[int] = deque([start])
    explored: Set[int] = {start}
    parent: Dict[int, Optional[int]] = {start: None}

    nodes_generated = 1
    nodes_expanded = 0
    basic_ops = 0
    max_frontier = 1
    adj = graph.adj

    while frontier:
        current = frontier.popleft()
        nodes_expanded += 1

        for neighbor, _weight in adj[current]:
            basic_ops += 1
            if neighbor not in explored:
                explored.add(neighbor)
                parent[neighbor] = current
                nodes_generated += 1

                if neighbor == goal:
                    route = _reconstruct_route(parent, goal)
                    return SearchResult(
                        algorithm="BFS",
                        found=True,
                        path=route,
                        depth=len(route) - 1,
                        cost=graph.path_cost(route),
                        nodes_generated=nodes_generated,
                        nodes_expanded=nodes_expanded,
                        basic_ops=basic_ops,
                        max_frontier=max_frontier,
                        elapsed_seconds=time.perf_counter() - t0,
                    )

                frontier.append(neighbor)
                if len(frontier) > max_frontier:
                    max_frontier = len(frontier)

    return SearchResult(
        algorithm="BFS",
        found=False,
        path=[],
        depth=-1,
        cost=-1,
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        basic_ops=basic_ops,
        max_frontier=max_frontier,
        elapsed_seconds=time.perf_counter() - t0,
    )


def uniform_cost_search(
    graph: HospitalFloorGraph, start: int, goal: int
) -> SearchResult:
    """Iterative min-heap UCS (Dijkstra-style) with goal test on expansion.

    Guarantees minimum cumulative travel-time cost ``C*`` on graphs with
    strictly positive edge weights.

    Basic operation: binary min-heap pop/push priority-queue relaxation.
    """
    t0 = time.perf_counter()

    heap: List[Tuple[int, int]] = [(0, start)]
    best_cost: Dict[int, int] = {start: 0}
    parent: Dict[int, Optional[int]] = {start: None}
    closed: Set[int] = set()

    nodes_generated = 1
    nodes_expanded = 0
    basic_ops = 1  # Initial heap push
    max_frontier = 1
    adj = graph.adj

    while heap:
        g_curr, current = heapq.heappop(heap)
        basic_ops += 1

        if current in closed:
            continue
        closed.add(current)
        nodes_expanded += 1

        if current == goal:
            route = _reconstruct_route(parent, goal)
            return SearchResult(
                algorithm="UCS",
                found=True,
                path=route,
                depth=len(route) - 1,
                cost=g_curr,
                nodes_generated=nodes_generated,
                nodes_expanded=nodes_expanded,
                basic_ops=basic_ops,
                max_frontier=max_frontier,
                elapsed_seconds=time.perf_counter() - t0,
            )

        for neighbor, weight in adj[current]:
            if neighbor in closed:
                continue
            cand_cost = g_curr + weight
            prev = best_cost.get(neighbor)
            if prev is None or cand_cost < prev:
                best_cost[neighbor] = cand_cost
                parent[neighbor] = current
                heapq.heappush(heap, (cand_cost, neighbor))
                basic_ops += 1
                nodes_generated += 1
                if len(heap) > max_frontier:
                    max_frontier = len(heap)

    return SearchResult(
        algorithm="UCS",
        found=False,
        path=[],
        depth=-1,
        cost=-1,
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        basic_ops=basic_ops,
        max_frontier=max_frontier,
        elapsed_seconds=time.perf_counter() - t0,
    )


def depth_limited_search(
    adj: List[List[Tuple[int, int]]],
    current: int,
    goal: int,
    limit: int,
    path: List[int],
    on_path: Set[int],
    stats: Dict[str, int],
) -> Tuple[Optional[List[int]], bool]:
    """Recursive Depth-Limited Search (DLS) helper used by IDDFS.

    Tracks ``on_path`` solely along the active recursion stack so search
    memory scales as ``O(d)`` instead of storing a global explored table.

    Basic operation: recursive invocation of ``depth_limited_search``.
    """
    stats["basic_ops"] += 1
    if len(path) > stats["max_frontier"]:
        stats["max_frontier"] = len(path)

    if current == goal:
        return path.copy(), False

    if limit == 0:
        return None, True

    stats["nodes_expanded"] += 1
    cutoff_seen = False

    for neighbor, _weight in adj[current]:
        if neighbor in on_path:
            continue
        stats["nodes_generated"] += 1
        path.append(neighbor)
        on_path.add(neighbor)

        found_path, child_cutoff = depth_limited_search(
            adj, neighbor, goal, limit - 1, path, on_path, stats
        )
        if found_path is not None:
            return found_path, False
        if child_cutoff:
            cutoff_seen = True

        on_path.remove(neighbor)
        path.pop()

    return None, cutoff_seen


def iterative_deepening_search(
    graph: HospitalFloorGraph,
    start: int,
    goal: int,
    max_depth: Optional[int] = None,
) -> SearchResult:
    """IDDFS repeatedly executing recursive DLS for limits ``0 .. max_depth``.

    Defaults ``max_depth`` to ``graph.tree_max_depth + 2`` when omitted so
    unreachable goals terminate cleanly on cyclic hospital graphs.
    """
    t0 = time.perf_counter()
    depth_cap = (
        max_depth if max_depth is not None else graph.tree_max_depth + 2
    )

    stats: Dict[str, int] = {
        "nodes_generated": 0,
        "nodes_expanded": 0,
        "basic_ops": 0,
        "max_frontier": 0,
    }
    adj = graph.adj

    for limit in range(depth_cap + 1):
        stats["nodes_generated"] += 1
        path = [start]
        on_path: Set[int] = {start}
        solution, cutoff = depth_limited_search(
            adj, start, goal, limit, path, on_path, stats
        )
        if solution is not None:
            return SearchResult(
                algorithm="IDDFS",
                found=True,
                path=solution,
                depth=len(solution) - 1,
                cost=graph.path_cost(solution),
                nodes_generated=stats["nodes_generated"],
                nodes_expanded=stats["nodes_expanded"],
                basic_ops=stats["basic_ops"],
                max_frontier=stats["max_frontier"],
                elapsed_seconds=time.perf_counter() - t0,
            )
        if not cutoff:
            break

    return SearchResult(
        algorithm="IDDFS",
        found=False,
        path=[],
        depth=-1,
        cost=-1,
        nodes_generated=stats["nodes_generated"],
        nodes_expanded=stats["nodes_expanded"],
        basic_ops=stats["basic_ops"],
        max_frontier=stats["max_frontier"],
        elapsed_seconds=time.perf_counter() - t0,
    )
