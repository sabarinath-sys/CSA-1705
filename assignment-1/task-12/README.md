# Task 12 – Re-evaluate and Adapt the Design (Day-4 Design Challenge, 8 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## A. Impact Analysis (2 Marks)

On Day 4, a power restart combined with a ward-door barcode-reader outage leaves the robot uncertain which of $k$ candidate junctions $B_0 = \{s_1, \dots, s_k\} \subseteq V$ it occupies.

- **Broken Assumptions:**
  1. **Full Observability fails:** The robot can no longer identify its unique physical vertex $s$.
  2. **Single Known Initial State fails:** Search can no longer begin from a deterministic root $s_0 = 0$.
- **Why Knowledge Becomes Part of the State:** Because actions execute without knowing the true underlying location, the planner must reason over **what the robot knows** — its **belief state** $B \subseteq V$, defined as the set of all physical junctions consistent with the initial uncertainty, action sequence executed, and any surviving sensor observations.

## B. Evaluation of the Original Design (2 Marks)

- **Can Baseline BFS / UCS / IDDFS Be Used Unmodified?** **No.** Every baseline algorithm tracks a single integer vertex ID `s` and emits an open-loop sequence valid only from `s0`. Executing that plan when the robot actually woke up at another junction in $B_0$ leads to wall collisions, wrong wards, or unrecoverable stranding.
- **New State Representation & Blowup:** Each search state becomes a non-empty subset $B \in 2^V \setminus \{\emptyset\}$. In general, a graph with $|V|$ junctions has $2^{|V|} - 1$ possible belief states (and even restricted to subsets of size $\le k$, up to $\sum_{j=1}^{k} \binom{|V|}{j} = O(|V|^k)$). Directly applying single-state search is therefore both **incorrect** and **computationally unacceptable**.

## C. Adaptation / Redesign (2 Marks)

We **REDESIGN** the Day-4 planner in [`../src/belief_state_search.py`](../src/belief_state_search.py) on a connected **$6 \times 6$ hospital ward grid** (36 junctions, 13 interior corridor partitions, Central Docking Station at node `0`) with deterministic wall-bump cardinal actions (`N, S, E, W`). Two belief-state designs are implemented and compared for $k \in \{2, 4, 8\}$ (`seed = 192524331`):

1. **Sensorless (Conformant) Belief-State BFS:** Searches directly over `frozenset[int]` belief states using `N, S, E, W`, applying `B' = {move(s, a) for s in B}`, until `B == {0}`.
2. **Local-Sensor + Belief-State Search (Recommended Redesign):** Exploits still-working local sensors — `(wing_quadrant, open_corridor_degree)` — to immediately partition $B_0$ into disjoint, smaller observation classes $\{B_o\}$, then runs exact conformant BFS on each class independently to guarantee docking at `{0}`.

*(Notice: even if a sensor reading does not uniquely isolate a single junction, it collapses belief uncertainty substantially before the first step is ever driven.)*

## D. Evidence-Based Defence (2 Marks)

Raw output from [`../results/day4_results.json`](../results/day4_results.json):

| $k$ | Initial Belief $B_0$ | Strategy | Found | Plan Len | Belief States Gen | Belief States Exp | Obs Groups | Time (s) |
|---|---|---|---|---|---|---|---|---|
| **2** | `[2, 21]` | Sensorless (Conformant) | `True` | 6 | 200 | 100 | 1 | 0.000287 |
| **2** | `[2, 21]` | **Local-Sensor + Belief** | `True` | 6 | **42** | **32** | 2 | **0.000086** |
| **4** | `[4, 7, 16, 28]` | Sensorless (Conformant) | `True` | 10 | 9,480 | 5,415 | 1 | 0.017427 |
| **4** | `[4, 7, 16, 28]` | **Local-Sensor + Belief** | `True` | **8** | **97** | **79** | 4 | **0.000175** |
| **8** | `[2, 9, 11, 12, 23, 25, 31, 33]` | Sensorless (Conformant) | `True` | 13 | 333,206 | 227,560 | 1 | 1.674148 |
| **8** | `[2, 9, 11, 12, 23, 25, 31, 33]` | **Local-Sensor + Belief** | `True` | **11** | **867** | **643** | 5 | **0.001481** |

### Sample Verified Plans (`k = 8`)
- **Sensorless (13 moves, valid for all 8 starts):** `S, N, W, W, N, E, N, W, W, N, W, W, N`
- **Local-Sensor (worst-case 11 moves across 5 sensor classes):**
  - `Q0_deg2`: `N, N`
  - `Q0_deg3`: `W, W`
  - `Q1_deg3`: `W, W, N, W, W, W`
  - `Q2_deg3`: `N, N, N, N, W, N`
  - `Q3_deg2`: `N, E, N, W, N, W, N, N, W, W, W`

*(All plans were verified end-to-end in `test_day4_belief_search_correctness` by simulating every starting junction `s in B0` and confirming termination at dock `0`.)*

![Day-4 Belief-State Comparison](../results/day4_belief_comparison.png)

### Defence
Pure conformant (sensorless) search scales catastrophically as initial uncertainty rises: jumping from $k = 2 \to 4 \to 8$ multiplies generated belief states from **`200 -> 9,480 (47×) -> 333,206 (1,666×)`**, pushing planning time to `1.674 s` on just a 36-node floor grid. Redesigning the robot to fuse **cheap local sensors (quadrant beacon + open-corridor count)** with belief-state BFS reduces belief states at $k = 8$ by **`384.3×`** (`867` vs. `333,206`), slashes runtime by **`1,130.4×`** (`1.48 ms` vs. `1.674 s`), and even shortens worst-case travel from `13` to `11` moves. Even if all sensors completely fail, conformant belief-state search remains available as an emergency fallback on small zones.
