# Task 9 – Record Experimental Performance (3 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Experimental Setup

- **Hardware / Runtime:** `Python 3.14.7`, `Windows-11-10.0.26300-SP0`, `AMD64 Family 25 Model 117 Stepping 2, AuthenticAMD`.
- **Graph Parameters:** `seed = 192524331`, `branching_factor = 3`, `cross_edge_ratio = 0.06`, edge weights `6–42 s`, isolated unreachable node `N - 1`.
- **Timing Protocol:** **5 repetitions** per `(N, algorithm)` reporting mean, standard deviation, min, and max wall-clock time via `time.perf_counter()`.
- **Memory Protocol:** `max_frontier` (queue/heap/stack count) plus peak Python heap allocation (`Peak Heap KB`) measured in a separate `tracemalloc` pass so tracing overhead does not distort timing.
- **Raw Data:** [`../results/benchmark_results.json`](../results/benchmark_results.json).

## Graph Preprocessing Costs

| States ($N$) | Undirected Edges ($|E|$) | Cross-Corridor Loops | Goal Node ($d$) | Optimal $C^*$ (s) | Build Time (s) |
|---|---|---|---|---|---|
| 1,000 | 1,057 | 59 | `649` (6) | 94 | 0.001016 |
| 10,000 | 10,597 | 599 | `6232` (8) | 112 | 0.006653 |
| 100,000 | 105,997 | 5,999 | `56096` (10) | 134 | 0.084258 |
| 1,000,000 | 1,059,997 | 59,999 | `504868` (12) | 212 | 0.779770 |

## Search Performance Table

| States ($N$) | $d$ | Algorithm | Cost (s) | Min Hops? | Opt Cost? | Nodes Gen | Nodes Exp | Basic Ops | Max Frontier | Peak Heap (KB) | Mean Time (s) | Std Dev (s) | Min–Max (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **1,000** | 6 | BFS | 94 | Yes | Yes | 650 | 217 | 875 | 433 | 62.05 | **0.000118** | 0.000006 | 0.000112–0.000125 |
| **1,000** | 6 | UCS | 94 | Yes | Yes | 884 | 582 | 1,469 | 328 | 125.02 | 0.000390 | 0.000024 | 0.000369–0.000430 |
| **1,000** | 6 | IDDFS | 94 | Yes | Yes | 1,000 | 328 | 1,000 | **7** | **1.39** | 0.000321 | 0.000010 | 0.000308–0.000330 |
| **10,000** | 8 | BFS | 112 | Yes | Yes | 6,233 | 2,078 | 8,570 | 4,155 | 974.38 | **0.001413** | 0.000089 | 0.001260–0.001493 |
| **10,000** | 8 | UCS | 112 | Yes | Yes | 6,661 | 3,392 | 10,074 | 3,276 | 936.08 | 0.003446 | 0.000491 | 0.003165–0.004317 |
| **10,000** | 8 | IDDFS | 112 | Yes | Yes | 11,802 | 3,731 | 11,802 | **9** | **2.34** | 0.003998 | 0.000079 | 0.003924–0.004132 |
| **100,000** | 10 | BFS | 134 | Yes | Yes | 56,097 | 18,699 | 77,154 | 37,397 | 6,123.60 | **0.014791** | 0.001198 | 0.012750–0.015663 |
| **100,000** | 10 | UCS | 134 | Yes | Yes | **52,120** | 25,779 | 78,050 | 26,556 | 10,009.02 | 0.057231 | 0.007235 | 0.045770–0.062679 |
| **100,000** | 10 | IDDFS | 134 | Yes | Yes | 113,074 | 35,694 | 113,074 | **11** | **2.34** | 0.042764 | 0.003964 | 0.038563–0.048237 |
| **1,000,000** | 12 | BFS | 212 | Yes | Yes | 504,869 | 168,290 | 693,276 | 336,579 | 48,982.38 | **0.127361** | 0.009243 | 0.118029–0.138895 |
| **1,000,000** | 12 | UCS | 212 | Yes | Yes | 935,989 | 800,493 | 1,745,894 | 235,562 | 145,116.79 | 2.361529 | 0.034476 | 2.322350–2.391950 |
| **1,000,000** | 12 | IDDFS | 212 | Yes | Yes | 1,043,964 | 331,227 | 1,043,964 | **13** | **2.55** | 0.424600 | 0.027507 | 0.379577–0.448718 |

## Scaling Plots

![Execution Time Scaling](../results/runtime_comparison.png)
![Nodes Generated Scaling](../results/nodes_comparison.png)
![Memory Scaling Comparison](../results/memory_comparison.png)
