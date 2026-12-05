# Benford's Law & Leading-Digit Equidistribution in Discrete Dynamical Systems

Empirical and analytical study comparing first-significant-digit distributions against **Benford's Law**, $P(d) = \log_{10}(1 + 1/d)$, across three contrasting discrete dynamical systems:

1. **Geometric Powers ($2^k$)** — Classic Weyl equidistribution benchmark on the circle $\mathbb{T} = \mathbb{R}/\mathbb{Z}$ via irrational rotation $\{k \log_{10} 2\}$.
2. **Collatz ($3n + 1$) Orbits** — Multiplicative-additive integer trajectories aggregated over $1 \le n \le 50{,}000$ ($5{,}075{,}114$ total iterates).
3. **Kaprekar's Routine ($w$-digit base-10 maps)** — Bounded-width digit-permutation contractions for $w \in \{4, 5, 6\}$.

![Leading-Digit Distributions vs. Benford's Law](figures/benford_comparison.svg)

---

## Key Empirical Findings

| System | Total Iterates | MAD | TVD | KL Divergence | Conformity |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **Benford Benchmark ($2^k, k < 10{,}000$)** | 10,000 | 0.000054 | 0.000242 | 0.000000 | Exact Weyl equidistribution |
| **Collatz $3n+1$ ($1 \le n \le 50{,}000$)** | 5,075,114 | 0.005520 | 0.024840 | 0.003227 | Close Benford conformity ($\mathrm{MAD} < 0.006$) |
| **Kaprekar's Routine ($w = 4$)** | 51,065 | 0.094510 | 0.425297 | — | Strongly non-Benford (bounded attractor `6174`) |
| **Kaprekar's Routine ($w = 5$, sampled)** | 65,545 | 0.142748 | 0.642367 | — | Strongly non-Benford (short cycle attractors) |
| **Kaprekar's Routine ($w = 6$, sampled)** | 118,797 | 0.136721 | 0.615245 | — | Strongly non-Benford (attractors `549945`, `631764`) |

### Why Collatz Approaches Benford While Kaprekar Violates It
- **Collatz ($3n+1$):** The alternating multiplicative steps ($\times 3$ and $\div 2$) shift magnitudes across logarithmic scales in $\mathbb{R}/\mathbb{Z}$, driving leading digits toward $\log_{10}(1 + 1/d)$ as $N_{\max}$ grows. A small residual excess at digit `4` ($11.65\%$ observed vs. $9.69\%$ Benford) reflects the ubiquitous terminal cycle $4 \to 2 \to 1$ across all $50{,}000$ trajectories.
- **Kaprekar's Routine:** Fixed-width Kaprekar maps operate on a *bounded* state space $[0, 10^w - 1]$ without scale-invariant multiplicative drift. Orbits collapse within a few iterations onto fixed points (`6174` for $w=4$, which concentrates digit `6` at $29.91\%$) rather than equidistributing modulo $1$ in log-space.

![Collatz MAD Convergence](figures/collatz_mad_convergence.svg)

---

## Reproducibility (Zero External Dependencies)

The entire simulation and SVG figure generation run in pure Python 3 standard library:

```bash
python3 analyze_benford.py
```

Outputs are written to `results/benford_summary.json`, `figures/benford_comparison.svg`, and `figures/collatz_mad_convergence.svg`.

---

## Author

**Atreya Ghoshal** — B.Sc. (Honours) Mathematics, Manipal University Jaipur | [atreya21.github.io](https://atreya21.github.io)
