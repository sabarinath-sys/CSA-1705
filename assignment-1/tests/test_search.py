"""Automated verification suite for CSA1705 Assignment 1.

Author: Sabarinath (192524331)
"""

from __future__ import annotations

from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from belief_state_search import (
    HospitalWardGrid,
    local_sensor_belief_bfs,
    sensorless_belief_bfs,
)
from hospital_graph import DEFAULT_SEED, HospitalFloorGraph
from search_algorithms import (
    breadth_first_search,
    iterative_deepening_search,
    uniform_cost_search,
)


def _assert_valid_path(graph: HospitalFloorGraph, path: list[int], start: int, goal: int) -> int:
    assert path[0] == start
    assert path[-1] == goal
    total = 0
    for u, v in zip(path, path[1:]):
        total += graph.edge_weight(u, v)
    return total


def test_start_equals_goal() -> None:
    graph = HospitalFloorGraph(num_nodes=250, seed=DEFAULT_SEED)
    for fn in (breadth_first_search, uniform_cost_search, iterative_deepening_search):
        res = fn(graph, 0, 0)
        assert res.found is True
        assert res.path == [0]
        assert res.depth == 0
        assert res.cost == 0


def test_reachable_goal_optimality_and_validity() -> None:
    graph = HospitalFloorGraph(num_nodes=500, cross_edge_ratio=0.08, seed=DEFAULT_SEED)
    goal, min_depth = graph.select_goal_at_exact_depth(4, fraction_in_layer=0.5)

    res_bfs = breadth_first_search(graph, 0, goal)
    res_ucs = uniform_cost_search(graph, 0, goal)
    res_iddfs = iterative_deepening_search(graph, 0, goal, max_depth=min_depth + 1)

    assert res_bfs.found and res_ucs.found and res_iddfs.found
    assert res_bfs.depth == min_depth
    assert res_iddfs.depth == min_depth
    assert res_ucs.cost == _assert_valid_path(graph, res_ucs.path, 0, goal)
    assert res_bfs.cost == _assert_valid_path(graph, res_bfs.path, 0, goal)
    assert res_iddfs.cost == _assert_valid_path(graph, res_iddfs.path, 0, goal)
    # UCS must achieve cost <= every other strategy on positive-weight graphs.
    assert res_ucs.cost <= res_bfs.cost
    assert res_ucs.cost <= res_iddfs.cost
    # IDDFS memory proxy stays strictly linear in depth.
    assert res_iddfs.max_frontier == min_depth + 1


def test_unreachable_isolated_ward() -> None:
    graph = HospitalFloorGraph(num_nodes=120, seed=DEFAULT_SEED)
    isolated = graph.isolated_node

    res_bfs = breadth_first_search(graph, 0, isolated)
    res_ucs = uniform_cost_search(graph, 0, isolated)
    res_iddfs = iterative_deepening_search(
        graph, 0, isolated, max_depth=graph.tree_max_depth
    )

    assert not res_bfs.found and res_bfs.depth == -1 and res_bfs.cost == -1
    assert not res_ucs.found and res_ucs.depth == -1 and res_ucs.cost == -1
    assert not res_iddfs.found and res_iddfs.depth == -1 and res_iddfs.cost == -1


def test_ucs_beats_or_matches_bfs_on_weighted_shortcut() -> None:
    # Build a small hand-crafted hospital graph where fewer hops costs more time.
    graph = HospitalFloorGraph(num_nodes=5, cross_edge_ratio=0.0, seed=7)
    graph.adj = [
        [(1, 5), (3, 100)],
        [(0, 5), (2, 5)],
        [(1, 5), (3, 5)],
        [(0, 100), (2, 5)],
        [],
    ]
    res_bfs = breadth_first_search(graph, 0, 3)
    res_ucs = uniform_cost_search(graph, 0, 3)

    assert res_bfs.depth == 1 and res_bfs.cost == 100
    assert res_ucs.depth == 3 and res_ucs.cost == 15


def test_day4_belief_search_correctness() -> None:
    grid = HospitalWardGrid()
    assert grid.is_fully_connected()

    for k in (2, 4, 8):
        b0 = grid.sample_initial_belief(k, seed=DEFAULT_SEED)
        res_sl = sensorless_belief_bfs(grid, b0)
        res_ls = local_sensor_belief_bfs(grid, b0)

        assert res_sl.found is True
        assert res_ls.found is True
        # Verify conformant plan docks every possible starting junction.
        plan_all = res_sl.sample_plan["all"]
        for start in b0:
            assert grid.simulate_plan(start, plan_all) == grid.dock
        # Verify every local-sensor sub-plan docks every state in its class.
        for start in b0:
            q, deg = grid.sensor_reading[start]
            label = f"Q{q}_deg{deg}"
            assert grid.simulate_plan(start, res_ls.sample_plan[label]) == grid.dock
