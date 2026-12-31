# CSA1705 – Artificial Intelligence | Assignment 1 (CO1)

**SIMATS Engineering**  
**Course Code & Title:** CSA1705 – Artificial Intelligence  
**Assignment Title:** Design, Analyse and Validate an Efficient Search Strategy for a Hospital Medicine-Delivery Robot  
**Student Name:** Sabarinath  
**Register Number:** 192524331  
**Academic Year / Semester:** 2026–2027  
**Nature of Assignment:** Individual | **Total Marks:** 50 | **Date of Submission:** 31-12-2026  

---

## Individual Task Submissions (Tasks 1–12)

Each task is placed in its own directory for independent evaluation and submission:

| Task | Title | Marks | Link |
|---|---|---|---|
| **Task 1** | Design the Agent and the Search Algorithms | 5 | [task-01/README.md](task-01/README.md) |
| **Task 2** | Identify the Basic Operation | 2 | [task-02/README.md](task-02/README.md) |
| **Task 3** | Derive Time and Space Complexity Functions | 6 | [task-03/README.md](task-03/README.md) |
| **Task 4** | Best, Average and Worst-Case Analysis | 4 | [task-04/README.md](task-04/README.md) |
| **Task 5** | Asymptotic Analysis | 3 | [task-05/README.md](task-05/README.md) |
| **Task 6** | Formulate the Recurrence Relation | 3 | [task-06/README.md](task-06/README.md) |
| **Task 7** | Solve the Recurrence Relation | 4 | [task-07/README.md](task-07/README.md) |
| **Task 8** | Implement and Test the Algorithms | 4 | [task-08/README.md](task-08/README.md) |
| **Task 9** | Record Experimental Performance | 3 | [task-09/README.md](task-09/README.md) |
| **Task 10** | Compare Theory with Experiments | 4 | [task-10/README.md](task-10/README.md) |
| **Task 11** | Recommend and Defend the Final Design | 4 | [task-11/README.md](task-11/README.md) |
| **Task 12** | Re-evaluate and Adapt the Design (Day 4) | 8 | [task-12/README.md](task-12/README.md) |

---

## Repository Contents

- [`src/hospital_graph.py`](src/hospital_graph.py) — Seeded multi-zone hospital graph generator (`seed = 192524331`, $1,000 \to 1,000,000$ vertices) modeling corridors, vertical lift shafts, cross-corridor shortcuts, and one isolated unreachable ward.
- [`src/search_algorithms.py`](src/search_algorithms.py) — Instrumented implementations of **BFS** (iterative FIFO queue), **UCS** (iterative min-heap priority queue), and **IDDFS** (recursive Depth-Limited Search with active-path cycle checks).
- [`src/belief_state_search.py`](src/belief_state_search.py) — Day-4 partially observable localization module comparing **Sensorless (Conformant)** vs. **Local-Sensor + Belief-State BFS** on a partitioned $6 \times 6$ hospital ward grid for $k \in \{2, 4, 8\}$.
- [`src/run_experiments.py`](src/run_experiments.py) — Automated experiment driver (edge-case checks, 5 timed repetitions per config, separate `tracemalloc` peak-heap profiling, JSON export, and log-scale Matplotlib plots).
- [`tests/test_search.py`](tests/test_search.py) — `pytest` verification suite covering base cases, optimality, weighted shortcuts, isolated wards, and end-to-end simulation of Day-4 plans.
- [`results/`](results/) — Generated JSON telemetry (`benchmark_results.json`, `day4_results.json`) and PNG figures.

---

## TASK 1 – Design the Agent and the Search Algorithms (5 Marks)

### 1.1 PEAS Specification & Environment Properties

| Dimension | Delivery Robot Specification |
|---|---|
| **P (Performance)** | Deliver the right medication to the target ward quickly (minimal cumulative seconds), avoid collisions, guarantee valid routes (or report unreachability), and stay within onboard RAM budgets. |
| **E (Environment)** | Large multi-wing hospital layout represented as a weighted undirected graph ($1,000$ to $1,000,000+$ junctions, corridors, and lift shafts) with strictly positive travel times ($6\text{–}42\text{ s}$). |
| **A (Actuators)** | Motorized differential-drive base for corridor traversal, elevator call/door relay, and secure medicine-locker release mechanism. |
| **S (Sensors)** | Odometry and RFID/floor beacons for localization, proximity/bumper sensors for obstacle safety, and a ward-door barcode reader (which experiences a fault in Task 12 / Day 4). |

**Task Environment Classification (Baseline, Tasks 1–11):**
- **Fully Observable:** Reliable beacons identify the exact current node $s \in V$ *(changes to Partially Observable in Day 4)*.
- **Deterministic:** Commanding a move along an adjacent corridor $(u, v)$ reliably places the robot at $v$ in $c(u, v)$ seconds.
- **Sequential:** Early corridor and lift choices govern which wings remain accessible and determine total delivery duration.
- **Static:** Floor connectivity and edge travel times remain fixed while planning runs.
- **Discrete:** Locations are finite vertices $V$ and movements are atomic transitions $E$.
- **Single-Agent:** Routing treats the hospital floor as a single planning robot without adversarial agents.

### 1.2 Rational-Agent View & Historical Roots

The robot embodies the **Acting Rationally** paradigm of AI: instead of trying to replicate human cognition, it selects an action sequence that maximizes its performance measure (minimum-time safe delivery) given its percepts and internal map. Architecturally, it separates **problem formulation** (defining states, actions, goal tests, and step costs) from **domain-independent search**. That separation traces directly back to the foundational work of Newell, Shaw, and Simon (*Logic Theorist* and the *General Problem Solver*, 1956–1959) and early state-space search theory (Moore's BFS, Dijkstra's shortest-path algorithm, and later iterative deepening), which showed that systematic graph exploration can solve complex planning problems without hand-coded route tables.

### 1.3 Formal Problem Formulation

- **State Space ($S$):** Finite set of hospital locations $V = \{0, 1, \dots, N - 1\}$.
- **Initial State ($s_0$):** Vertex `0` (Central Pharmacy).
- **Actions ($\text{Actions}(s)$):** Traverse any incident undirected edge $(s, v) \in E$.
- **Transition Model ($\text{Result}(s, a)$):** Stepping across $(s, v)$ transitions deterministically from vertex $s$ to vertex $v$.
- **Goal Test ($\text{GoalTest}(s)$):** Evaluates to `True` iff $s = s_{\text{goal}}$.
- **Path Cost ($g(n)$):** Additive edge travel time along the route, $g(n) = \sum_{i=0}^{k-1} c(v_i, v_{i+1})$, with every weight bounded below by $\epsilon = 6\text{ s}$.

### 1.4 Three Distinct Uninformed Search Strategies

1. **Breadth-First Search (BFS) — Iterative FIFO Queue Graph Search**
   - *Design:* Processes vertices strictly by hop depth using a `collections.deque`, records visited nodes in an `explored` hash set, and checks the goal immediately upon generation.
   - *Role:* Establishes a fast minimum-hop baseline while exposing exponential frontier growth at scale.
   - *Data-structure setup:* Adjacency list ($\Theta(|V| + |E|)$), FIFO queue, `explored` set, and `parent` map.

2. **Uniform-Cost Search (UCS) — Iterative Min-Heap Priority Queue Graph Search**
   - *Design:* Maintains a binary min-heap (`heapq`) keyed by cumulative travel time $g(n)$ and performs the goal test only when a vertex is **popped (expanded)**, skipping stale duplicate entries via a `closed` set.
   - *Role:* Guarantees the true minimum travel-time route $C^*$ when corridor, spine, and lift edges carry heterogeneous weights ($6\text{–}42\text{ s}$).
   - *Data-structure setup:* Adjacency list ($\Theta(|V| + |E|)$), min-heap frontier, `best_cost` table, `closed` set, and `parent` map.

3. **Iterative Deepening Depth-First Search (IDDFS) — Recursive Depth-Limited Search (DLS)**
   - *Design:* Calls a **recursive** `depth_limited_search` for increasing depth caps $\ell = 0, 1, \dots, \text{max\_depth}$, preventing cycles via an active-path set (`on_path`) containing only ancestors of the current branch.
   - *Role:* Avoids storing a global `explored` table, compressing search memory to $\Theta(d)$ while still discovering a minimum-hop path.
   - *Data-structure setup:* Adjacency list ($\Theta(|V| + |E|)$), call stack, active `path` list, and `on_path` set.

Detailed pseudocode for all three algorithms is included in [task-01/README.md](task-01/README.md).

---

## TASK 2 – Identify the Basic Operation (2 Marks)

| Algorithm | Basic Operation | Location in Code | Scaling Rationale |
|---|---|---|---|
| **BFS** | Neighbor membership check `if neighbor not in explored` | Inner loop over `adj[current]` in `breadth_first_search` | Runs once per directed adjacency of every expanded vertex ($O(1)$ average hash lookup); drives total runtime as $\Theta(\min(b^d, |V| + |E|))$. |
| **UCS** | Binary min-heap `heappop` / `heappush` priority-queue relaxation | Outer pop and inner improvement check in `uniform_cost_search` | Each heap update costs $O(\log |\text{frontier}|)$ and dominates runtime once the priority queue scales toward $|V|$. |
| **IDDFS** | Recursive invocation `depth_limited_search(...)` | Inside the neighbor loop of `depth_limited_search` | Each tree node reached within limit $\ell$ spawns exactly one recursive frame; total invocations scale as $\Theta(b^d)$ across iterations $0 \dots d$. |

See [task-02/README.md](task-02/README.md) for the complete breakdown.

---

## TASK 3 – Derive Time and Space Complexity Functions (6 Marks)

Let $b = 3$ be the backbone branching factor, $d$ the minimum-hop goal depth, $C^*$ the optimal travel-time cost, and $\epsilon = 6\text{ s}$ the minimum edge weight.

- **Graph Preprocessing (shared):** $T_{\text{prep}} = \Theta(|V| + |E|)$ and $S_{\text{prep}} = \Theta(|V| + |E|)$.
- **BFS:** $N_{\text{BFS}}(b, d) = \sum_{i=0}^{d} b^i = \frac{b^{d+1} - 1}{b - 1} = \Theta(b^d)$, bounded on a finite graph by $T_{\text{BFS}} = \Theta(\min(b^d, |V| + |E|))$ and $S_{\text{BFS}} = \Theta(\min(b^d, |V|))$.
- **UCS:** $T_{\text{UCS}} = O\!\left(\min\!\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; (|V| + |E|)\log |V|\right)\right)$ and $S_{\text{UCS}} = O\!\left(\min\!\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; |V|\right)\right)$.
- **IDDFS:** Nodes across limits $0 \dots d$ satisfy $N_{\text{IDDFS}}(b, d) = \sum_{\ell=0}^{d} (d + 1 - \ell) b^\ell \le b^d \left(\frac{b}{b-1}\right)^2 = \Theta(b^d)$, with search-only space $S_{\text{IDDFS}} = \Theta(d)$.

Full step-by-step derivations appear in [task-03/README.md](task-03/README.md).

---

## TASK 4 – Best, Average and Worst-Case Analysis (4 Marks)

| Algorithm | Best Case | Average Case | Worst Case |
|---|---|---|---|
| **BFS** | $s_0 = g$ ($d=0$): 1 node, $\Theta(1)$ | Goal midway through layer $d$: $\Theta(b^d)$ nodes & space | Unreachable or last node at depth $d$: $\Theta(|V| + |E|)$ time, $\Theta(|V|)$ space |
| **UCS** | $s_0 = g$ ($C^*=0$): $\Theta(1)$ | Roughly half of vertices with $g(n) \le C^*$ expanded | Many low-cost detours or unreachable ward: $\Theta((|V| + |E|)\log |V|)$ time, $\Theta(|V|)$ space |
| **IDDFS** | $s_0 = g$: $\Theta(1)$ (leftmost depth-$d$ goal still pays $\Theta(b^{d-1})$ prior iterations) | Goal midway across depth $d$: $\Theta(b^d)$ time, $\Theta(d)$ space | Unreachable/cyclic up to `max_depth`: $\Theta(b^{\text{max\_depth}})$ time, $\Theta(\text{max\_depth})$ space |

See [task-04/README.md](task-04/README.md) for scenario details.

---

## TASK 5 – Asymptotic Analysis (3 Marks)

- **BFS:** $T(N) = O(|V|+|E|)$, $\Omega(1)$, $\Theta(b^d)$ at depth $d$; space $O(|V|)$.
- **UCS:** $T(N) = O((|V|+|E|)\log |V|)$, $\Omega(1)$, $\Theta(b^{1+\lfloor C^*/\epsilon \rfloor})$ when $C^*$ is small relative to depth; space $O(|V|)$.
- **IDDFS:** $T(N) = O(b^d)$, $\Omega(1)$, $\Theta(b^d)$ at fixed depth $d$; search space $\Theta(d)$.
- **Primary scaling bottleneck ($1,000 \to 1,000,000+$):** **RAM** constrains BFS/UCS (peak heap reached `48.98 MB` / `145.12 MB` at $N = 10^6$), whereas **CPU time** (redundant re-expansion on cyclic edges) constrains IDDFS even though its heap stayed at `2.55 KB`.

See [task-05/README.md](task-05/README.md).

---

## TASK 6 – Formulate the Recurrence Relation (3 Marks)

For recursive `depth_limited_search` at remaining depth limit $\ell$ with branching factor $b$:

$$T(\ell) = b \cdot T(\ell - 1) + c_1 b + c_0, \qquad T(0) = c_0$$

See [task-06/README.md](task-06/README.md) for the decomposition into recursive calls, non-recursive work, and base cases.

---

## TASK 7 – Solve the Recurrence Relation (4 Marks)

Expanding iteratively down to $\ell = 0$ (with $c = c_1 + c_0/b$):

$$T(\ell) = c_0 b^\ell + c b \frac{b^\ell - 1}{b - 1} = \Theta(b^\ell)$$

Summing over iterative deepening limits $\ell = 0 \dots d$ yields $T_{\text{IDDFS}}(d) = \sum_{\ell=0}^{d} \Theta(b^\ell) = \Theta(b^d)$ — adding only a constant factor $\frac{b}{b-1}$ ($1.5\times$ for $b = 3$ on a tree) over a single depth-$d$ pass. See [task-07/README.md](task-07/README.md).

---

## TASK 8 – Implement and Test the Algorithms (4 Marks)

- **Environment:** Python `3.14.7` on `Windows-11-10.0.26300-SP0` (`AMD64 Family 25 Model 117 Stepping 2, AuthenticAMD`), deterministic seed `192524331`.
- **`pytest tests/test_search.py -v`:** **`5 passed in 1.70s`**, including a weighted-shortcut test confirming UCS (`15 s`, 3 hops) beats BFS (`100 s`, 1 hop) and simulation verification of every Day-4 plan across $k \in \{2, 4, 8\}$.
- **Edge Cases ($N = 1,000$):**

| Scenario | Algorithm | Found | Depth | Cost (s) | Nodes Gen | Nodes Exp | Max Frontier |
|---|---|---|---|---|---|---|---|
| `start == goal` (`0`) | BFS / UCS / IDDFS | `True` | 0 | 0 | 1 | 0 / 1 / 0 | 1 |
| Reachable (`649`) | BFS | `True` | 6 | 94 | 650 | 217 | 433 |
| Reachable (`649`) | UCS | `True` | 6 | 94 | 884 | 582 | 328 |
| Reachable (`649`) | IDDFS | `True` | 6 | 94 | 1,000 | 328 | 7 |
| Unreachable (`999`) | BFS | `False` | -1 | -1 | 999 | 999 | 666 |
| Unreachable (`999`) | UCS | `False` | -1 | -1 | 1,015 | 999 | 328 |
| Unreachable (`999`) | IDDFS (`cap=6`) | `False` | -1 | -1 | 1,646 | 561 | 7 |

See [task-08/README.md](task-08/README.md).

---

## TASK 9 – Record Experimental Performance (3 Marks)

Means reflect **5 timed repetitions** per `(N, algorithm)` with `seed = 192524331`; `Peak Heap (KB)` is measured in a dedicated `tracemalloc` pass.

| States ($N$) | Goal ($d$) | Algorithm | Cost (s) | Opt? | Nodes Gen | Nodes Exp | Basic Ops | Max Frontier | Peak Heap (KB) | Mean Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| **1,000** | `649` (6) | BFS | 94 | Yes | 650 | 217 | 875 | 433 | 62.05 | 0.000118 |
| **1,000** | `649` (6) | UCS | 94 | Yes | 884 | 582 | 1,469 | 328 | 125.02 | 0.000390 |
| **1,000** | `649` (6) | IDDFS | 94 | Yes | 1,000 | 328 | 1,000 | **7** | **1.39** | 0.000321 |
| **10,000** | `6232` (8) | BFS | 112 | Yes | 6,233 | 2,078 | 8,570 | 4,155 | 974.38 | 0.001413 |
| **10,000** | `6232` (8) | UCS | 112 | Yes | 6,661 | 3,392 | 10,074 | 3,276 | 936.08 | 0.003446 |
| **10,000** | `6232` (8) | IDDFS | 112 | Yes | 11,802 | 3,731 | 11,802 | **9** | **2.34** | 0.003998 |
| **100,000** | `56096` (10) | BFS | 134 | Yes | 56,097 | 18,699 | 77,154 | 37,397 | 6,123.60 | 0.014791 |
| **100,000** | `56096` (10) | UCS | 134 | Yes | **52,120** | 25,779 | 78,050 | 26,556 | 10,009.02 | 0.057231 |
| **100,000** | `56096` (10) | IDDFS | 134 | Yes | 113,074 | 35,694 | 113,074 | **11** | **2.34** | 0.042764 |
| **1,000,000** | `504868` (12) | BFS | 212 | Yes | 504,869 | 168,290 | 693,276 | 336,579 | 48,982.38 | **0.127361** |
| **1,000,000** | `504868` (12) | UCS | 212 | Yes | 935,989 | 800,493 | 1,745,894 | 235,562 | 145,116.79 | 2.361529 |
| **1,000,000** | `504868` (12) | IDDFS | 212 | Yes | 1,043,964 | 331,227 | 1,043,964 | **13** | **2.55** | 0.424600 |

![Execution Time Scaling](results/runtime_comparison.png)
![Nodes Generated Scaling](results/nodes_comparison.png)
![Memory Scaling Comparison](results/memory_comparison.png)

See [task-09/README.md](task-09/README.md) for preprocessing times, min/max/std spreads, and raw JSON references.

---

## TASK 10 – Compare Theory with Experiments (4 Marks)

- **BFS tracks $b^d$ precisely:** Node generation jumped `650 -> 6,233 (9.59×) -> 56,097 (9.00×) -> 504,869 (9.00×)` as depth increased by `2` per step — directly confirming $b^2 = 3^2 = 9$.
- **IDDFS matches $\Theta(d)$ space:** `max_frontier` grew strictly as `7 -> 9 -> 11 -> 13` ($d+1$), and `tracemalloc` peak search heap stayed at `1.39 -> 2.55 KB` (**56,909×** smaller than UCS and **19,209×** smaller than BFS at $N = 10^6$).
- **UCS cost-frontier jump:** At $N = 100,000$ ($C^* = 134\text{ s}$), UCS actually generated *fewer* nodes than BFS (`52,120` vs `56,097`), yet at $N = 1,000,000$ ($C^* = 212\text{ s}$) it expanded `800,493` nodes (`2.36 s`) due to $O(\log |V|)$ heap overhead and many cheaper competing branches with $g(n) < 212$.
- **Path costs across scales:** Short local cross-corridors (`max_shortcut_span = 36`) rarely jumped past main atrium spine edges, so all three algorithms happened to match $C^*$ on the four benchmark goals; our dedicated unit test confirms UCS strictly beats BFS (`15 s` vs `100 s`) when a multi-hop cheap bypass exists.

See [task-10/README.md](task-10/README.md).

---

## TASK 11 – Recommend and Defend the Final Design (4 Marks)

**Primary Recommendation:** Deploy **Uniform-Cost Search (UCS)** on the central routing server (or high-RAM onboard computer) for normal hospital deliveries up to $1,000,000$ states to guarantee minimum travel time $C^*$, while keeping **IDDFS** as a **deterministic low-memory fallback mode** on constrained embedded controllers (using `2.55 KB` search heap instead of `145 MB`). See [task-11/README.md](task-11/README.md) for the full trade-off matrix and justification.

---

## TASK 12 – Re-evaluate and Adapt the Design (Day 4, 8 Marks)

When a Day-4 power fault disables the ward-door barcode reader, the robot awakens uncertain among $k$ possible junctions $B_0 \subseteq V$ — violating **full observability** and **known initial state**. We therefore redesign the planner around **belief states** $B \in 2^V$ on a `6 × 6` hospital ward grid (`36` junctions, `13` interior partitions, docking station at node `0`).

| $k$ | Strategy | Found | Plan Len | Belief States Gen | Belief States Exp | Groups | Time (s) |
|---|---|---|---|---|---|---|---|
| **2** | Sensorless (Conformant) | `True` | 6 | 200 | 100 | 1 | 0.000287 |
| **2** | Local-Sensor + Belief | `True` | 6 | **42** | **32** | 2 | **0.000086** |
| **4** | Sensorless (Conformant) | `True` | 10 | 9,480 | 5,415 | 1 | 0.017427 |
| **4** | Local-Sensor + Belief | `True` | 8 | **97** | **79** | 4 | **0.000175** |
| **8** | Sensorless (Conformant) | `True` | 13 | 333,206 | 227,560 | 1 | 1.674148 |
| **8** | Local-Sensor + Belief | `True` | 11 | **867** | **643** | 5 | **0.001481** |

At $k = 8$, combining functioning local sensors (**wing quadrant beacon + open-corridor degree**) with belief-state BFS reduces belief states generated by **$384\times$** (`867` vs `333,206`) and planning time by **$1,130\times$** (`1.48 ms` vs `1.67 s`).

![Day-4 Belief-State Comparison](results/day4_belief_comparison.png)

See [task-12/README.md](task-12/README.md) for full impact analysis, plan traces, and defence.
