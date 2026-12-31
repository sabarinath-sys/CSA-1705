# Task 2 – Identify the Basic Operation (2 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

The **basic operation** is the single most frequently executed, cost-governing step inside an algorithm's innermost loop whose count grows proportionally with total runtime.

| Algorithm | Identified Basic Operation | Exact Location (`src/search_algorithms.py`) | Why Appropriate & Empirical Scaling |
|---|---|---|---|
| **BFS** | Hash-set lookup `if neighbor not in explored` | Inside `for neighbor, _weight in adj[current]:` of `breadth_first_search` | Every incident corridor of every expanded vertex executes this $O(1)$ average check once. At $N = 10^6$, it ran **693,276** times (vs. 168,290 expansions), scaling smoothly as $\Theta(\min(b^d, |V| + |E|))$. |
| **UCS** | Binary min-heap priority-queue operation (`heappop` / `heappush` relaxation) | Loop header (`heappop`) and relaxation branch (`heappush`) of `uniform_cost_search` | Each heap mutation costs $O(\log |\text{frontier}|)$ rather than $O(1)$, making it both frequent and computationally dominant. At $N = 10^6$, **1,745,894** heap operations drove the `2.36 s` runtime. |
| **IDDFS (Recursive DLS)** | Recursive call `depth_limited_search(...)` | Inside `for neighbor, _weight in adj[current]:` (plus initial root calls) | Each visited tree node at depth $\le \ell$ generates one stack frame, directly linking runtime to the recurrence relation in Tasks 6–7. At $N = 10^6$, it executed **1,043,964** recursive calls. |

## Measured Basic-Operation Counts (`seed = 192524331`)

| States ($N$) | Goal Depth ($d$) | BFS Checks | UCS Heap Ops | IDDFS Recursive Calls |
|---|---|---|---|---|
| 1,000 | 6 | 875 | 1,469 | 1,000 |
| 10,000 | 8 | 8,570 | 10,074 | 11,802 |
| 100,000 | 10 | 77,154 | 78,050 | 113,074 |
| 1,000,000 | 12 | 693,276 | 1,745,894 | 1,043,964 |
