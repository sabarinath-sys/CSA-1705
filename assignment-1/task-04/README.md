# Task 4 – Best, Average and Worst-Case Analysis (4 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Summary Matrix

| Algorithm | Best Case | Average Case | Worst Case |
|---|---|---|---|
| **BFS** | **Start = Goal ($d = 0$):** Early check returns `[start]` immediately with 1 node generated — $\Theta(1)$ time, $\Theta(1)$ space. (If goal is the first neighbor at $d = 1$: $\Theta(b)$.) | Goal placed roughly halfway across level $d$: generates $\approx \frac{b^{d+1}-1}{b-1} - \frac{b^d}{2} = \Theta(b^d)$ nodes with $\Theta(b^d)$ frontier memory. | **Unreachable isolated ward** or last vertex in layer $d$: traverses the entire reachable component — $\Theta(|V| + |E|)$ time and $\Theta(|V|)$ space. |
| **UCS** | **Start = Goal ($C^* = 0$):** Root pops immediately in 1 `heappop` — $\Theta(1)$ time & space. (A very cheap direct corridor beats expensive alternatives in $O(b \log b)$.) | Goal reached after expanding roughly half of vertices with $g(n) \le C^*$ — $O\!\left(\min\!\left(b^{1+\lfloor C^*/\epsilon\rfloor}, (|V|+|E|)\log |V|\right)\right)$. | **High $C^*$ with many cheap detours** or **unreachable ward**: must pop all $|V|-1$ reachable vertices before confirming failure — $\Theta((|V|+|E|)\log |V|)$ time, $\Theta(|V|)$ space. |
| **IDDFS** | **Start = Goal ($d = 0$):** Limit $\ell = 0$ matches immediately — $\Theta(1)$. *(If goal is at depth $d \ge 1$ on the leftmost branch, prior iterations $0 \dots d-1$ still execute, costing $\Theta(b^{d-1})$.)* | Goal midway across level $d$: re-expands levels $0 \dots d-1$ plus half of level $d$ — $\Theta(b^d)$ time, $\Theta(d)$ search space. | **Unreachable ward** or rightmost leaf on a cyclic graph: exhausts every simple path up to `max_depth` — $\Theta(b_{\text{eff}}^{\text{max\_depth}})$ time, still $\Theta(\text{max\_depth})$ search space. |

## Concrete Hospital Scenarios

1. **Best Case (`goal = 0`, Pharmacy):** All three algorithms return in microseconds (`0.000000–0.000005 s`) with `max_frontier = 1`.
2. **Average Case (typical ward halfway in layer $d$):** Matches our benchmark setup (`fraction_in_layer = 0.45`), where BFS generated `504,869` of `1,000,000` nodes at $d = 12$.
3. **Worst Case (`goal = 999`, Isolated Quarantine Ward on `N = 1,000`):** BFS and UCS visit all `999` reachable vertices before reporting failure (`found = False`), while IDDFS capped at `max_depth = 6` generates `1,646` nodes yet keeps `max_frontier = 7`. *(Note: without `max_depth`, IDDFS on a graph with cycles would explore exponentially long simple paths before terminating.)*
