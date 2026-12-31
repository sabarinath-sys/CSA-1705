# Task 7 – Solve the Recurrence Relation (4 Marks)

**Student Name:** Sabarinath | **Register Number:** 192524331  
**Course:** CSA1705 – Artificial Intelligence | **Assignment:** 1 (CO1)

---

## Recurrence to Solve

From Task 6, define $c = c_1 + \frac{c_0}{b} > 0$ so the non-recursive work simplifies to $cb$:

$$T(\ell) = b \cdot T(\ell - 1) + c b, \qquad T(0) = c_0, \qquad b > 1$$

## Method Selection: Iteration (Repeated Substitution)

The Master Theorem applies to divide-and-conquer recurrences of the form $T(n) = a T(n/b) + f(n)$ where problem size shrinks multiplicatively. Here, the remaining depth $\ell$ shrinks **additively** ($\ell \to \ell - 1$), so the **Iteration (Expansion) Method** solves the recurrence directly and cleanly.

## Step-by-Step Solution

$$\begin{aligned}
T(\ell) &= b \cdot T(\ell - 1) + c b \\
        &= b\big(b \cdot T(\ell - 2) + c b\big) + c b = b^2 T(\ell - 2) + c(b^2 + b) \\
        &= b^2\big(b \cdot T(\ell - 3) + c b\big) + c(b^2 + b) = b^3 T(\ell - 3) + c(b^3 + b^2 + b) \\
        &\;\;\vdots \\
        &\text{After } k \text{ substitutions:} \\
        &= b^k T(\ell - k) + c \sum_{i=1}^{k} b^i
\end{aligned}$$

Setting $k = \ell$ reaches the base case $T(0) = c_0$:

$$T(\ell) = b^\ell T(0) + c \sum_{i=1}^{\ell} b^i = c_0 b^\ell + c b \cdot \frac{b^\ell - 1}{b - 1}$$

Simplifying dominant terms as $\ell \to \infty$ (with $b > 1$):

$$T(\ell) = \left(c_0 + \frac{c b}{b - 1}\right) b^\ell - \frac{c b}{b - 1} = \Theta(b^\ell)$$

## Sanity Check by Substitution (Base & Inductive Step)

- **Base ($\ell = 0$):** $c_0 b^0 + cb \cdot \frac{b^0 - 1}{b - 1} = c_0 = T(0)$. ✓
- **Step:** Plugging into $b T(\ell - 1) + cb$ yields:
  $$b\!\left(c_0 b^{\ell-1} + cb\frac{b^{\ell-1}-1}{b-1}\right) + cb = c_0 b^\ell + cb\frac{b^\ell - b + (b - 1)}{b - 1} = c_0 b^\ell + cb\frac{b^\ell - 1}{b - 1} = T(\ell).\;\checkmark$$

## Extension to Full IDDFS

`iterative_deepening_search` runs `depth_limited_search` for $\ell = 0, 1, \dots, d$:

$$T_{\text{IDDFS}}(d) = \sum_{\ell=0}^{d} T(\ell) = \sum_{\ell=0}^{d} \Theta(b^\ell) = \Theta\!\left(\frac{b^{d+1} - 1}{b - 1}\right) = \Theta(b^d)$$

## Growth Interpretation

Runtime grows **exponentially** in depth $\ell$ (base $b$). Because the geometric sum is dominated by its final depth $\ell = d$, re-running limits $0 \dots d - 1$ only multiplies runtime by at most $\frac{b}{b - 1}$ ($1.5\times$ for $b = 3$ on a tree) — a modest constant overhead paid in exchange for $\Theta(d)$ stack memory.
