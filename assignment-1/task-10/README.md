# Task 10 – Compare Theory with Experiments (4 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## 1. BFS Follows $\Theta(b^d)$ Precisely

Because each tenfold jump in $N$ adds $\Delta d = 2$ levels in a ternary tree ($b = 3$), theory predicts node generation should multiply by $b^2 = 9.0\times$ per step:

| Transition | Observed BFS Nodes | Empirical Ratio | Theoretical $b^2$ |
|---|---|---|---|
| $1,000 \to 10,000$ | $650 \to 6,233$ | **9.59×** | 9.00× |
| $10,000 \to 100,000$ | $6,233 \to 56,097$ | **9.00×** | 9.00× |
| $100,000 \to 1,000,000$ | $56,097 \to 504,869$ | **9.00×** | 9.00× |

Wall-clock runtime tracked slightly above $9\times$ ($12.0\times$, $10.5\times$, $8.6\times$) because hash-table resizing and CPU cache misses intensify once `explored` and `parent` exceed L3 cache capacity at $N \ge 10^5$.

## 2. IDDFS Confirms $\Theta(d)$ Search Memory & Constant Re-Expansion Factor

- **Memory match:** `max_frontier` equaled `d + 1` at every scale (`7 -> 9 -> 11 -> 13`). Measured peak search heap via `tracemalloc` remained effectively flat (`1.39 KB -> 2.34 KB -> 2.34 KB -> 2.55 KB`). At $N = 1,000,000$, IDDFS used **19,209× less** search heap than BFS (`48,982.38 KB`) and **56,909× less** than UCS (`145,116.79 KB`).
- **Time overhead match:** On a tree with $b = 3$, Task 3 bounds IDDFS node visits by at most $\left(\frac{b}{b-1}\right)^2 = 2.25\times$ BFS. Observed ratios `IDDFS / BFS` were `1.54×` ($1\text{k}$), `1.89×` ($10\text{k}$), `2.02×` ($100\text{k}$), and `2.07×` ($1\text{M}$) — matching theory tightly, with slight extra work from the $6\%$ cross-corridor cycles!

## 3. UCS Cost-Contour Behavior & Priority-Queue Overhead

- At $N = 100,000$ ($C^* = 134\text{ s}$), UCS actually generated **fewer** nodes than BFS (`52,120` vs `56,097`), yet ran **3.87× slower** (`0.057231 s` vs `0.014791 s`) because every `heappop`/`heappush` incurs $O(\log |\text{heap}|)$ work and Python tuple allocations (`(g, node)`), whereas BFS performs $O(1)$ deque/set operations.
- At $N = 1,000,000$ ($C^* = 212\text{ s}$), the higher optimal cost forced UCS to expand **800,493** vertices (`4.76×` more expansions than BFS) before popping node `504868`, raising runtime to `2.361529 s` and peak heap to `145.12 MB` (due to `best_cost`, `parent`, `closed`, and stale heap entries). This cleanly validates the theoretical bound $O\!\left(b^{1 + \lfloor C^*/\epsilon \rfloor}\right)$ and the $\log |V|$ heap factor.

## 4. Why Observed Path Costs Matched Across All Three Algorithms

On the four benchmark graphs, all three algorithms achieved the exact same travel time (`94 s`, `112 s`, `134 s`, `212 s`). This occurred because local cross-corridors (`max_shortcut_span = 36`) connect nearby nodes within the same subtree rather than bridging across major atrium spine edges. Our unit test `test_ucs_beats_or_matches_bfs_on_weighted_shortcut` demonstrates explicitly that when a multi-hop cheap bypass competes with a high-cost single hop, BFS chooses the expensive 1-hop path (`100 s`) while UCS guarantees the true optimum (`15 s`, 3 hops).
