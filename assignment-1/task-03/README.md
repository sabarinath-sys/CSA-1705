# Task 3 – Derive Time and Space Complexity Functions (6 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Notation

- $|V| = N$: number of hospital locations (vertices).
- $|E|$: number of corridors and lift shafts ($\approx 1.06 N$ in our generated hospital graphs with $b = 3$ and $6\%$ cross-corridors).
- $b$: effective branching factor ($b = 3$ on the corridor backbone).
- $d$: depth (hop count) of the shallowest reachable goal.
- $C^*$: optimal cumulative travel-time cost from Central Pharmacy to the goal.
- $\epsilon > 0$: minimum positive edge travel time ($\epsilon = 6\text{ s}$).

## 1. Shared Graph Preprocessing

Constructing the adjacency list iterates over all $N - 1$ backbone edges and $0.06(N - 1)$ cross-corridor attempts, giving:

$$T_{\text{prep}}(|V|, |E|) = \Theta(|V| + |E|), \qquad S_{\text{prep}}(|V|, |E|) = \Theta(|V| + |E|)$$

## 2. Breadth-First Search (BFS)

On a tree of uniform branching factor $b$ with early goal testing at depth $d$, the worst-case number of generated nodes is:

$$N_{\text{BFS}}(b, d) = \sum_{i=0}^{d} b^i = 1 + b + b^2 + \dots + b^d = \frac{b^{d+1} - 1}{b - 1} = \Theta(b^d)$$

Because graph search maintains an `explored` hash set, no vertex is expanded more than once and each undirected edge is inspected at most twice:

$$T_{\text{BFS}} = \Theta\!\left(\min\!\left(b^d,\; |V| + |E|\right)\right)$$

At depth $d$, the frontier queue holds at most $O(b^d)$ vertices and `explored`/`parent` hold at most $|V|$ entries:

$$S_{\text{BFS}} = \Theta\!\left(\min\!\left(b^d,\; |V|\right)\right)$$

Including graph preprocessing: $T_{\text{total, BFS}} = \Theta(|V| + |E|)$ once $b^d \ge |V|$.

## 3. Uniform-Cost Search (UCS)

Since every step costs at least $\epsilon = 6\text{ s}$, any node expanded before the optimal goal at cost $C^*$ has depth at most $\lfloor C^* / \epsilon \rfloor$. Thus the cost-driven node bound is:

$$N_{\text{UCS}} \le \sum_{i=0}^{\lfloor C^*/\epsilon \rfloor} b^i = O\!\left(b^{1 + \lfloor C^*/\epsilon \rfloor}\right)$$

Each priority-queue push or pop operates on a binary min-heap of size $F \le |V|$ (or at most $2|E|$ duplicate entries with lazy deletion), taking $O(\log F) = O(\log |V|)$ time per operation:

$$T_{\text{UCS}} = O\!\left(\min\!\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; (|V| + |E|)\log |V|\right)\right)$$

$$S_{\text{UCS}} = O\!\left(\min\!\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; |V|\right)\right)$$

*(With lazy deletion, duplicate entries in the heap are bounded by $O(|E|)$, which is still $O(|V|)$ on sparse hospital graphs where $|E| \approx 1.06|V|$.)*

## 4. Iterative Deepening Depth-First Search (IDDFS)

A single recursive DLS call with limit $\ell$ visits at most $\sum_{i=0}^{\ell} b^i$ nodes. Summing over all limits $\ell = 0, 1, \dots, d$, a depth-$i$ node appears in $(d + 1 - i)$ separate iterations:

$$N_{\text{IDDFS}}(b, d) = \sum_{i=0}^{d} (d + 1 - i)\, b^i = b^d \sum_{k=0}^{d} (k + 1)\, b^{-k}$$

Using the infinite-series bound $\sum_{k=0}^{\infty} (k + 1) x^k = \frac{1}{(1 - x)^2}$ for $x = \frac{1}{b} < 1$:

$$N_{\text{IDDFS}}(b, d) < b^d \left(\frac{1}{1 - 1/b}\right)^2 = b^d \left(\frac{b}{b - 1}\right)^2 = \Theta(b^d)$$

For $b = 3$, $\left(\frac{3}{2}\right)^2 = 2.25$, so repeating shallower levels adds only a constant overhead factor on a tree. *(On cyclic graphs without a global `explored` set, cross-corridors modestly raise the effective branching factor $b_{\text{eff}} > b$.)*

Because our recursive implementation streams neighbors directly from `adj[current]` and only maintains `path` and `on_path` for the active branch of length $\le d + 1$:

$$S_{\text{IDDFS}} = \Theta(d)$$

*(Or $O(b \cdot d)$ in textbook formulations that copy each node's sibling list onto the stack.)*

Including preprocessing, total memory is $\Theta(|V| + |E| + d)$ while **search-only** memory stays $\Theta(d)$.
