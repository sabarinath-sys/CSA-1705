# Task 6 – Formulate the Recurrence Relation (3 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Target Recursive Routine

Our recursive algorithm is `depth_limited_search(adj, current, goal, limit, path, on_path, stats)` in [`../src/search_algorithms.py`](../src/search_algorithms.py), invoked repeatedly by `iterative_deepening_search` for depth limits $\ell = 0, 1, \dots, d$.

## Decomposition of Work

| Component | Definition | Cost / Value |
|---|---|---|
| **Input size parameter** | Remaining depth limit allowed below the current node | $\ell \in \mathbb{Z}_{\ge 0}$ |
| **Base cases** | `current == goal` (solution found) or `limit == 0` (depth cutoff) | $T(0) = c_0 = \Theta(1)$ (no recursive call) |
| **Subproblem size** | Each recursive call decrements the depth limit by $1$ | $\ell - 1$ |
| **Number of recursive calls** | One call per neighbor `neighbor not in on_path` (at most the branching factor) | $b$ (in the worst-case tree model) |
| **Non-recursive overhead** | Counter updates, goal/limit checks ($c_0$), plus loop iteration and `path`/`on_path` push & pop per child ($c_1$ each) | $c_1 b + c_0$ |

## Worst-Case Recurrence Relation

Combining all terms for a single call of `depth_limited_search` at remaining depth $\ell$:

$$T(\ell) = b \cdot T(\ell - 1) + c_1 b + c_0, \qquad T(0) = c_0$$

where $b > 1$ is the branching factor and $c_0, c_1 > 0$ are platform-dependent constant costs.

*(For a cyclic hospital graph with cross-corridors, replacing $b$ with the effective unvisited branching factor $b_{\text{eff}} \ge b$ yields the same recurrence shape.)*
