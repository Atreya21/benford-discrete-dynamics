# Benford's Law in Discrete Dynamical Systems

Notes and Python scripts comparing first-significant-digit frequencies against Benford's Law, $P(d) = \log_{10}(1 + 1/d)$, across three discrete maps I have been studying:

1. **$2^k$ powers ($k < 10{,}000$):** The standard Weyl equidistribution benchmark, since $\{k \log_{10} 2\}$ is equidistributed modulo $1$.
2. **Collatz ($3n + 1$) orbits ($1 \le n \le 50{,}000$):** Aggregated across $5{,}075{,}114$ orbit iterates.
3. **Kaprekar's routine ($w = 4, 5, 6$):** Fixed-width base-10 digit-rearrangement maps.

![Leading-Digit Distributions vs. Benford's Law](figures/benford_comparison.svg)

## Motivation

While working on discrete integer maps (specifically recursive bounds in the Collatz map and generalized Kaprekar transformations), I wanted to test a basic structural question: when does a deterministic integer map behave like a scale-invariant multiplicative system in log-space, and when does it fail?

Reading Arno Berger and Theodore P. Hill's survey on Benford's Law in dynamical systems prompted me to run this side-by-side experiment.

## Results (`python3 analyze_benford.py`)

| System | Iterates | MAD | TVD | KL Divergence |
| :--- | ---: | ---: | ---: | ---: |
| $2^k$ powers ($k < 10{,}000$) | 10,000 | 0.000054 | 0.000242 | 0.000000 |
| Collatz ($1 \le n \le 50{,}000$) | 5,075,114 | 0.005520 | 0.024840 | 0.003227 |
| Kaprekar ($w = 4$, exhaustive) | 51,065 | 0.094510 | 0.425297 | — |
| Kaprekar ($w = 5$, 10k sample) | 65,545 | 0.142748 | 0.642367 | — |
| Kaprekar ($w = 6$, 10k sample) | 118,797 | 0.136721 | 0.615245 | — |

### Observations & Caveats

- **Collatz is close to Benford, not exact:** Under Nigrini's Mean Absolute Deviation (MAD) scale, `0.005520` falls just inside close conformity ($< 0.006$), and MAD drops steadily as $N_{\max}$ increases from $1{,}000$ (`0.009870`) to $50{,}000$ (`0.005520`). However, because the sample size is over $5$ million, a classical $\chi^2$ test still rejects exact Benford ($\chi^2 = 33{,}426.55$): digit `4` appears at `11.65%` vs. `9.69%` expected, largely because every trajectory ends in the $4 \to 2 \to 1$ cycle and odd steps multiply by $3n+1$ before halving.
- **Kaprekar breaks Benford completely:** Unlike Collatz or $2^k$, a fixed-width Kaprekar map lives on a bounded state space $[0, 10^w - 1]$ and contracts within a few steps onto short attractors (`6174` for $w=4$, pushing leading digit `6` to `29.91%`). Without unbounded multiplicative scaling across orders of magnitude, leading-digit equidistribution cannot hold.

![Collatz MAD Convergence](figures/collatz_mad_convergence.svg)

## Running Locally

Requires Python 3 only (standard library):

```bash
python3 analyze_benford.py
```

Full digit-by-digit frequencies and convergence checkpoints are saved in `results/benford_summary.json`.

---
Atreya Ghoshal · B.Sc. (Hons.) Mathematics, Manipal University Jaipur · [atreya21.github.io](https://atreya21.github.io)
