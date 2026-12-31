# Task 11 – Recommend and Defend the Final Design (4 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Final Recommendation

Deploy a **two-tier uninformed routing architecture** on the hospital delivery robot:

1. **Primary Planner (Server / Full-Memory Mode): Uniform-Cost Search (UCS)** for all routine medicine deliveries across maps up to $1,000,000+$ states.
2. **Fallback Planner (Embedded / Low-Memory Mode): Iterative Deepening DFS (IDDFS)** when onboard RAM is tightly constrained or memory pressure occurs during failover.

*(BFS is kept solely as an unweighted diagnostic baseline for hop-count auditing and connectivity verification.)*

## Quantitative Decision Matrix ($N = 1,000,000$, `seed = 192524331`)

| Criterion | BFS | UCS (Primary) | IDDFS (Fallback) |
|---|---|---|---|
| **Guarantees Min Travel Time ($C^*$)?** | No (ignores edge weights) | **Yes** (always optimal for $c > 0$) | No (ignores edge weights) |
| **Guarantees Min Hops ($d$)?** | Yes | No | Yes |
| **Peak Search Heap (`tracemalloc`)** | 48.98 MB | 145.12 MB | **2.55 KB** |
| **Max Frontier / Stack Entries** | 336,579 | 235,562 | **13** |
| **Mean Runtime at $10^6$ States** | **0.127 s** | 2.362 s | 0.425 s |
| **Best Operational Fit** | Connectivity checks | Cost-optimal dispatch | Constrained onboard MCU |

## Defence of the Recommendation

- **Clinical Priority — Delivery Time Optimality:** Hospital lifts ($18\text{–}42\text{ s}$) and corridors ($6\text{–}20\text{ s}$) have a $7\times$ weight spread. Only **UCS** guarantees the fastest possible arrival for time-critical medication, as verified in `test_ucs_beats_or_matches_bfs_on_weighted_shortcut` (`15 s` vs. BFS's `100 s`).
- **Acceptable Latency:** Even in unoptimized pure Python at $N = 1,000,000$, UCS finishes in `2.36 s` (while graph construction takes `0.78 s` once at startup and is amortized across thousands of runs). That planning delay is negligible compared to a `212 s` physical corridor trip.
- **Resilience Under Memory Limits:** If a robot loses Wi-Fi to the dispatch server and must plan locally on a small microcontroller, UCS's `145 MB` heap requirement becomes risky. **IDDFS** drops search heap overhead to **`2.55 KB`** while still finding a valid minimum-hop route in `0.425 s`.
- **Natural Future Upgrade:** Keeping UCS's priority-queue structure allows a direct future upgrade to **A\*** search by adding an admissible Euclidean/floor-distance heuristic $h(n)$ without re-architecting the planner.
