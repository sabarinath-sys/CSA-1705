# Task 8 – Implement and Test the Algorithms (4 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Implementation Modules

- [`../src/hospital_graph.py`](../src/hospital_graph.py) — Generates seeded hospital maps (`seed = 192524331`, `branching_factor = 3`, `cross_edge_ratio = 0.06`, edge weights `6–42 s`, node `N - 1` isolated as an unreachable ward).
- [`../src/search_algorithms.py`](../src/search_algorithms.py) — Clean, instrumented implementations of `breadth_first_search`, `uniform_cost_search`, `depth_limited_search` (recursive), and `iterative_deepening_search`.
- [`../src/belief_state_search.py`](../src/belief_state_search.py) — Day-4 belief-state planners (`sensorless_belief_bfs`, `local_sensor_belief_bfs`).
- [`../tests/test_search.py`](../tests/test_search.py) — Automated `pytest` verification suite.

## How to Run

```bash
cd assignment-1
pip install -r requirements.txt
python -m pytest tests/test_search.py -v
python src/run_experiments.py
```

## Automated Unit Test Output (`pytest`)

```text
tests/test_search.py::test_start_equals_goal PASSED
tests/test_search.py::test_reachable_goal_optimality_and_validity PASSED
tests/test_search.py::test_unreachable_isolated_ward PASSED
tests/test_search.py::test_ucs_beats_or_matches_bfs_on_weighted_shortcut PASSED
tests/test_search.py::test_day4_belief_search_correctness PASSED

5 passed in 1.70s
```

What each test verifies:
1. **`test_start_equals_goal`:** Immediate return `[0]` with `depth = 0`, `cost = 0` for all three algorithms.
2. **`test_reachable_goal_optimality_and_validity`:** Checks edge-by-edge path validity, exact cost reconstruction, minimum-hop optimality of BFS/IDDFS, `UCS.cost <= BFS.cost, IDDFS.cost`, and `IDDFS.max_frontier == depth + 1`.
3. **`test_unreachable_isolated_ward`:** Confirms clean failure (`found = False`, `depth = -1`, `cost = -1`) on isolated node `N - 1`.
4. **`test_ucs_beats_or_matches_bfs_on_weighted_shortcut`:** Uses a hand-crafted 5-node weighted shortcut graph (`direct edge = 100 s` vs. `3-hop route = 15 s`) confirming BFS picks `depth = 1, cost = 100 s` while UCS picks `depth = 3, cost = 15 s`.
5. **`test_day4_belief_search_correctness`:** Simulates every starting junction in `B0` for $k \in \{2, 4, 8\}$ through both the conformant plan and every local-sensor sub-plan, asserting all trajectories end at dock `0`.

## Edge-Case Validation Table ($N = 1,000$, `seed = 192524331`)

| Case | Goal | Algorithm | Found | Depth | Cost (s) | Nodes Gen | Nodes Exp | Basic Ops | Max Frontier | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| `start_equals_goal` | `0` | BFS | `True` | 0 | 0 | 1 | 0 | 0 | 1 | 0.000000 |
| `start_equals_goal` | `0` | UCS | `True` | 0 | 0 | 1 | 1 | 2 | 1 | 0.000005 |
| `start_equals_goal` | `0` | IDDFS | `True` | 0 | 0 | 1 | 0 | 1 | 1 | 0.000004 |
| `reachable_goal` | `649` | BFS | `True` | 6 | 94 | 650 | 217 | 875 | 433 | 0.000125 |
| `reachable_goal` | `649` | UCS | `True` | 6 | 94 | 884 | 582 | 1,469 | 328 | 0.000449 |
| `reachable_goal` | `649` | IDDFS | `True` | 6 | 94 | 1,000 | 328 | 1,000 | 7 | 0.000342 |
| `unreachable_goal` | `999` | BFS | `False` | -1 | -1 | 999 | 999 | 2,114 | 666 | 0.000252 |
| `unreachable_goal` | `999` | UCS | `False` | -1 | -1 | 1,015 | 999 | 2,030 | 328 | 0.000567 |
| `unreachable_goal` | `999` | IDDFS (`cap=6`) | `False` | -1 | -1 | 1,646 | 561 | 1,646 | 7 | 0.000537 |
