# Task 5 – Asymptotic Analysis (3 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Asymptotic Bounds Table

| Algorithm | Time Upper Bound ($O$) | Time Lower Bound ($\Omega$) | Tight Bound ($\Theta$, typical depth-$d$ target) | Search Space Bound |
|---|---|---|---|---|
| **BFS** | $O(\min(b^d,\; |V| + |E|))$ | $\Omega(1)$ | $\Theta(b^d)$ for $d \le \log_b |V|$ | $O(|V|)$ / $\Theta(b^d)$ |
| **UCS** | $O(\min(b^{1 + \lfloor C^*/\epsilon \rfloor},\; (|V| + |E|)\log |V|))$ | $\Omega(1)$ | $\Theta(b^{1 + \lfloor C^*/\epsilon \rfloor})$ when $C^* \ll \epsilon \log_b |V|$ | $O(|V|)$ |
| **IDDFS** | $O(b_{\text{eff}}^d)$ | $\Omega(1)$ | $\Theta(b_{\text{eff}}^d)$ | $\Theta(d)$ ($O(1)$ vs. $|V|$ exponentially) |

*(Note: on sparse hospital maps where $|E| = \Theta(|V|)$, graph-search upper bounds simplify to $O(|V|)$ for BFS and $O(|V| \log |V|)$ for UCS.)*

## Primary Limiting Factor as Hospital Size Grows ($1,000 \to 1,000,000+$)

- **BFS and UCS are memory-limited.** Maintaining `explored`/`closed` hash sets, `parent` dictionaries, and a frontier of width $\approx \frac{b-1}{b} \cdot N_{\text{gen}}$ forces RAM consumption to grow proportionally with $|V|$. On our $1,000,000$-node graph, `tracemalloc` recorded **48.98 MB** for BFS and **145.12 MB** for UCS just for search structures (on top of the graph adjacency list itself). In a $10,000,000$-node regional hospital network, UCS search state alone exceeds $1.4\text{ GB}$ in Python — exhausting small embedded robot RAM long before CPU time becomes unacceptable.
- **IDDFS is time-limited.** Even at $N = 1,000,000$ ($d = 12$), IDDFS consumed only **2.55 KB** of search heap (`max_frontier = 13`), practically constant relative to $N$. Its bottleneck is CPU time whenever cross-corridor cycles raise $b_{\text{eff}}$ or when the target ward lies deep in the graph without a depth heuristic.
