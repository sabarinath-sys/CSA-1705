# Task 1 – Design the Agent and the Search Algorithms (5 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## 1. PEAS Description

| PEAS Element | Specification for the Hospital Medicine-Delivery Robot |
|---|---|
| **Performance Measure (P)** | Deliver medicine to the exact requested ward with minimum cumulative travel time (seconds), zero collisions, guaranteed failure reporting when a ward is unreachable, and bounded onboard compute/RAM. |
| **Environment (E)** | Multi-wing hospital modeled as a weighted undirected graph ($N = 1,000 \to 1,000,000+$ vertices) containing standard ward corridors ($6\text{–}20\text{ s}$), main atrium spine corridors ($10\text{–}24\text{ s}$), vertical lift shafts ($18\text{–}42\text{ s}$), and cross-corridor shortcuts ($6\text{–}32\text{ s}$). |
| **Actuators (A)** | Differential-drive motors for edge traversal, elevator call/door-trigger interface, and electronic lock on the medicine payload bay. |
| **Sensors (S)** | Odometry and floor beacons for junction localization, bumper/obstacle detectors, and a ward-door barcode reader (which suffers an outage on Day 4 in Task 12). |

## 2. Environment Classification (Tasks 1–11 Baseline)

1. **Fully Observable:** Functioning localization beacons reveal the exact vertex occupied at every step *(breaks in Task 12)*.
2. **Deterministic:** Traversing an incident corridor $(u, v)$ always moves the robot to vertex $v$ with known duration $c(u, v)$.
3. **Sequential:** Choosing a corridor or lift alters future reachable junctions and accumulates total delivery cost.
4. **Static:** Graph topology and edge travel times remain unchanged while a route is computed.
5. **Discrete:** States are integer vertex IDs and actions are discrete edge transitions.
6. **Single-Agent:** Path planning models one delivery robot navigating a fixed map.

## 3. AI View & Connection to Early AI Problem Solving

The delivery robot implements the **Acting Rationally** view of AI: it chooses actions expected to achieve the best outcome under its performance measure rather than mimicking human thought processes. By separating **problem formulation** (what the states, operators, goal test, and costs are) from **general search algorithms**, it directly applies the paradigm introduced by Newell, Shaw, and Simon in the late 1950s (*General Problem Solver* and heuristic/uninformed state-space search), alongside classical shortest-path foundations (Moore 1959, Dijkstra 1959).

## 4. Formal Problem Formulation

- **States ($S$):** $V = \{0, 1, \dots, N - 1\}$.
- **Initial State ($s_0$):** Vertex `0` (Central Pharmacy).
- **Actions ($\text{Actions}(s)$):** All incident edges $(s, v) \in E$.
- **Transition Model ($\text{Result}(s, a)$):** Moves deterministically from $s$ to neighbor $v$.
- **Goal Test ($\text{GoalTest}(s)$):** Returns `True` iff $s = s_{\text{goal}}$.
- **Path Cost ($g(n)$):** Sum of positive edge weights along the route; $\min c(u, v) = \epsilon = 6\text{ s}$.

## 5. Three Distinct Uninformed Search Strategies

### 5.1 Breadth-First Search (BFS) — Iterative FIFO Queue Graph Search
- **Core Idea:** Explores outward in concentric hop layers using a FIFO `deque` and an `explored` set, performing an early goal test as soon as a neighbor is discovered.
- **Why Chosen:** Provides a minimum-hop baseline and makes exponential frontier RAM growth directly observable.
- **Preprocessing & Structures:** Adjacency list $O(|V| + |E|)$, `deque`, `explored` hash set, `parent` dictionary.

```text
ALGORITHM BREADTH_FIRST_SEARCH(graph, start, goal):
  if start == goal: return [start]
  frontier <- Deque([start])
  explored <- {start}
  parent   <- {start: None}
  while frontier is not empty:
    current <- frontier.popleft()
    for (neighbor, weight) in graph.adj[current]:
      if neighbor not in explored:
        explored.add(neighbor)
        parent[neighbor] <- current
        if neighbor == goal:
          return reconstruct_route(parent, goal)
        frontier.append(neighbor)
  return NOT_FOUND
```

### 5.2 Uniform-Cost Search (UCS) — Iterative Min-Heap Graph Search
- **Core Idea:** Always expands the unexpanded vertex with lowest cumulative travel time $g(n)$ using a binary min-heap. The goal test is delayed until **pop (expansion)** so no cheaper detour can be missed.
- **Why Chosen:** Hospital corridors and lifts have non-uniform travel times; UCS is required to guarantee minimum-time optimality $C^*$.
- **Preprocessing & Structures:** Adjacency list $O(|V| + |E|)$, min-heap, `best_cost` dictionary, `closed` set, `parent` dictionary.

```text
ALGORITHM UNIFORM_COST_SEARCH(graph, start, goal):
  heap      <- MinHeap([(0, start)])
  best_cost <- {start: 0}
  parent    <- {start: None}
  closed    <- {}
  while heap is not empty:
    (g_curr, current) <- heappop(heap)
    if current in closed: continue
    closed.add(current)
    if current == goal:
      return reconstruct_route(parent, goal)
    for (neighbor, weight) in graph.adj[current]:
      if neighbor in closed: continue
      cand <- g_curr + weight
      if neighbor not in best_cost or cand < best_cost[neighbor]:
        best_cost[neighbor] <- cand
        parent[neighbor]    <- current
        heappush(heap, (cand, neighbor))
  return NOT_FOUND
```

### 5.3 Iterative Deepening Depth-First Search (IDDFS) — Recursive DLS
- **Core Idea:** Executes a **recursive** depth-limited search (`depth_limited_search`) for increasing limits $\ell = 0, 1, \dots, \text{max\_depth}$. An `on_path` set tracks only active ancestors to reject cycles without allocating a global `explored` table.
- **Why Chosen:** Keeps search memory linear in depth ($\Theta(d)$) while still guaranteeing a shallowest-depth path on finite graphs.
- **Preprocessing & Structures:** Adjacency list $O(|V| + |E|)$, recursion call stack, active `path` list, `on_path` set.

```text
ALGORITHM DEPTH_LIMITED_SEARCH(adj, current, goal, limit, path, on_path):
  if current == goal: return (copy(path), False)
  if limit == 0:      return (None, True)        // depth cutoff hit
  cutoff_seen <- False
  for (neighbor, weight) in adj[current]:
    if neighbor in on_path: continue
    path.append(neighbor); on_path.add(neighbor)
    (sol, child_cutoff) <- DEPTH_LIMITED_SEARCH(adj, neighbor, goal, limit - 1, path, on_path)
    if sol is not None: return (sol, False)
    if child_cutoff: cutoff_seen <- True
    on_path.remove(neighbor); path.pop()
  return (None, cutoff_seen)

ALGORITHM ITERATIVE_DEEPENING_SEARCH(graph, start, goal, max_depth):
  for limit = 0 to max_depth:
    (sol, cutoff) <- DEPTH_LIMITED_SEARCH(graph.adj, start, goal, limit, [start], {start})
    if sol is not None: return sol
    if not cutoff: break
  return NOT_FOUND
```
