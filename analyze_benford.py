#!/usr/bin/env python3
"""
Benford's Law & Leading-Digit Equidistribution in Discrete Dynamical Systems.

Compares empirical first-significant-digit distributions against Benford's Law
P(d) = log10(1 + 1/d) across:
  1. Geometric powers 2^k (classic Weyl equidistribution benchmark)
  2. Collatz (3n + 1) trajectories for 1 <= n <= N_max
  3. Kaprekar's routine trajectories on w-digit integers (w = 4, 5, 6)

Zero external dependencies (pure Python 3 standard library).
Outputs:
  - results/benford_summary.json
  - figures/benford_comparison.svg
  - figures/collatz_mad_convergence.svg
"""

from __future__ import annotations

import json
import math
import os
import random
from typing import Dict, List, Tuple


def benford_expected(base: int = 10) -> Dict[int, float]:
    return {d: math.log(1.0 + 1.0 / d, base) for d in range(1, base)}


def leading_digit(n: int, base: int = 10) -> int:
    if n <= 0:
        raise ValueError("n must be positive")
    if base == 10:
        return int(str(n)[0])
    while n >= base:
        n //= base
    return n


def compute_metrics(counts: Dict[int, int], base: int = 10) -> Dict[str, object]:
    total = sum(counts.values())
    expected = benford_expected(base)
    empirical = {d: counts.get(d, 0) / total for d in range(1, base)}

    mad = sum(abs(empirical[d] - expected[d]) for d in range(1, base)) / (base - 1)
    tvd = 0.5 * sum(abs(empirical[d] - expected[d]) for d in range(1, base))
    chi2 = sum(
        ((counts.get(d, 0) - total * expected[d]) ** 2) / (total * expected[d])
        for d in range(1, base)
    )
    kl = sum(
        empirical[d] * math.log(empirical[d] / expected[d])
        for d in range(1, base)
        if empirical[d] > 0
    )

    return {
        "total_samples": total,
        "empirical": {str(d): round(empirical[d], 6) for d in range(1, base)},
        "expected": {str(d): round(expected[d], 6) for d in range(1, base)},
        "mad": round(mad, 6),
        "tvd": round(tvd, 6),
        "kl_divergence": round(kl, 6),
        "chi_square": round(chi2, 4),
    }


def geometric_powers_counts(k_max: int = 10000, base: int = 10) -> Dict[int, int]:
    """Use fractional parts of k * log10(2) to avoid bignum string overhead."""
    counts = {d: 0 for d in range(1, base)}
    log_r = math.log(2.0, base)
    for k in range(k_max):
        frac = (k * log_r) % 1.0
        val = base ** frac
        d = min(base - 1, max(1, int(math.floor(val + 1e-12))))
        counts[d] += 1
    return counts


def collatz_counts_with_checkpoints(
    checkpoints: List[int], base: int = 10
) -> Tuple[Dict[int, int], List[Dict[str, object]]]:
    counts = {d: 0 for d in range(1, base)}
    checkpoint_set = sorted(set(checkpoints))
    next_idx = 0
    n_max = checkpoint_set[-1]
    convergence = []

    for start in range(1, n_max + 1):
        x = start
        while True:
            counts[leading_digit(x, base)] += 1
            if x == 1:
                break
            x = (x // 2) if (x % 2 == 0) else (3 * x + 1)
        if next_idx < len(checkpoint_set) and start == checkpoint_set[next_idx]:
            m = compute_metrics(counts, base)
            convergence.append(
                {
                    "n_max": start,
                    "total_samples": m["total_samples"],
                    "mad": m["mad"],
                    "tvd": m["tvd"],
                    "kl_divergence": m["kl_divergence"],
                }
            )
            next_idx += 1

    return counts, convergence


def kaprekar_step(n: int, width: int) -> int:
    s = f"{n:0{width}d}"
    desc = int("".join(sorted(s, reverse=True)))
    asc = int("".join(sorted(s)))
    return desc - asc


def kaprekar_counts(width: int = 4, sample_limit: int = 10000, seed: int = 42) -> Dict[int, int]:
    counts = {d: 0 for d in range(1, 10)}
    low = 10 ** (width - 1)
    high = 10 ** width
    if high - low <= sample_limit:
        starts = list(range(low, high))
    else:
        rng = random.Random(seed)
        starts = rng.sample(range(low, high), sample_limit)

    for start in starts:
        seen = set()
        x = start
        while x > 0 and x not in seen:
            seen.add(x)
            counts[leading_digit(x, 10)] += 1
            x = kaprekar_step(x, width)
    return counts


def render_comparison_svg(
    out_path: str,
    expected: Dict[str, float],
    powers: Dict[str, float],
    collatz: Dict[str, float],
    kap4: Dict[str, float],
) -> None:
    width, height = 880, 440
    pad_l, pad_r, pad_t, pad_b = 70, 30, 65, 65
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b
    max_y = 0.36

    def y_px(val: float) -> float:
        return pad_t + plot_h * (1.0 - min(val, max_y) / max_y)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#0f172a"/>',
        '<text x="70" y="32" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="18" font-weight="700">Leading-Digit Distributions vs. Benford\'s Law (Base 10)</text>',
        '<text x="70" y="51" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="12">Comparing 2^k powers (k &lt; 10,000), Collatz orbits (n &lt;= 50,000), and 4-digit Kaprekar trajectories</text>',
    ]

    # Grid lines
    for tick in [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35]:
        yp = y_px(tick)
        lines.append(f'<line x1="{pad_l}" y1="{yp:.1f}" x2="{width - pad_r}" y2="{yp:.1f}" stroke="#1e293b" stroke-width="1"/>')
        lines.append(f'<text x="{pad_l - 10}" y="{yp + 4:.1f}" text-anchor="end" fill="#94a3b8" font-family="monospace" font-size="11">{int(round(tick * 100))}%</text>')

    group_w = plot_w / 9.0
    bar_w = group_w * 0.22
    series = [
        ("2^k Powers", powers, "#38bdf8"),
        ("Collatz 3n+1", collatz, "#f59e0b"),
        ("Kaprekar (w=4)", kap4, "#f43f5e"),
    ]

    benford_pts = []
    for i, d_int in enumerate(range(1, 10)):
        d = str(d_int)
        gx = pad_l + i * group_w + group_w * 0.17
        for s_idx, (_, data, color) in enumerate(series):
            val = data[d]
            bx = gx + s_idx * (bar_w + 2)
            by = y_px(val)
            bh = y_px(0.0) - by
            lines.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2" fill="{color}" opacity="0.9"/>')
        cx = gx + 1.5 * bar_w
        lines.append(f'<text x="{cx:.1f}" y="{height - pad_b + 20}" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="12">{d}</text>')
        benford_pts.append((cx, y_px(expected[d])))

    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in benford_pts)
    lines.append(f'<polyline fill="none" stroke="#e2e8f0" stroke-width="2.2" stroke-dasharray="5,3" points="{poly}"/>')
    for x, y in benford_pts:
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#e2e8f0"/>')

    # Legend
    lx = width - 250
    ly = 82
    lines.append(f'<rect x="{lx - 12}" y="{ly - 16}" width="230" height="88" rx="6" fill="#1e293b" stroke="#334155"/>')
    lines.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 18}" y2="{ly}" stroke="#e2e8f0" stroke-width="2.2" stroke-dasharray="5,3"/>')
    lines.append(f'<circle cx="{lx + 9}" cy="{ly}" r="3.5" fill="#e2e8f0"/>')
    lines.append(f'<text x="{lx + 26}" y="{ly + 4}" fill="#f8fafc" font-family="system-ui, sans-serif" font-size="11.5">Benford\'s Law log10(1+1/d)</text>')
    for idx, (label, _, color) in enumerate(series):
        yy = ly + 20 * (idx + 1)
        lines.append(f'<rect x="{lx}" y="{yy - 8}" width="14" height="10" rx="2" fill="{color}"/>')
        lines.append(f'<text x="{lx + 26}" y="{yy + 1}" fill="#e2e8f0" font-family="system-ui, sans-serif" font-size="11.5">{label}</text>')

    lines.append(f'<text x="{pad_l + plot_w / 2:.1f}" y="{height - 16}" text-anchor="middle" fill="#cbd5e1" font-family="system-ui, sans-serif" font-size="12">First Significant Digit d</text>')
    lines.append('</svg>')

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def render_convergence_svg(out_path: str, convergence: List[Dict[str, object]]) -> None:
    width, height = 880, 360
    pad_l, pad_r, pad_t, pad_b = 75, 35, 60, 55
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    max_mad = max(item["mad"] for item in convergence) * 1.15
    min_mad = 0.0

    def x_px(idx: int) -> float:
        if len(convergence) == 1:
            return pad_l + plot_w / 2.0
        return pad_l + (idx / (len(convergence) - 1)) * plot_w

    def y_px(val: float) -> float:
        return pad_t + plot_h * (1.0 - (val - min_mad) / (max_mad - min_mad))

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#0f172a"/>',
        '<text x="75" y="30" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="17" font-weight="700">Collatz Orbit Mean Absolute Deviation (MAD) from Benford\'s Law</text>',
        '<text x="75" y="48" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="12">Aggregated across all trajectories 1 &lt;= n &lt;= N_max (Nigrini close-conformity threshold: MAD &lt; 0.006)</text>',
    ]

    for i in range(5):
        val = max_mad * (i / 4.0)
        yp = y_px(val)
        lines.append(f'<line x1="{pad_l}" y1="{yp:.1f}" x2="{width - pad_r}" y2="{yp:.1f}" stroke="#1e293b" stroke-width="1"/>')
        lines.append(f'<text x="{pad_l - 8}" y="{yp + 4:.1f}" text-anchor="end" fill="#94a3b8" font-family="monospace" font-size="11">{val:.4f}</text>')

    pts = [(x_px(i), y_px(item["mad"])) for i, item in enumerate(convergence)]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    lines.append(f'<polyline fill="none" stroke="#f59e0b" stroke-width="2.5" points="{poly}"/>')

    for i, (x, y) in enumerate(pts):
        item = convergence[i]
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#fbbf24"/>')
        lines.append(f'<text x="{x:.1f}" y="{y - 10:.1f}" text-anchor="middle" fill="#fde68a" font-family="monospace" font-size="10.5">{item["mad"]:.4f}</text>')
        lines.append(f'<text x="{x:.1f}" y="{height - pad_b + 18}" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="11">N={item["n_max"]:,}</text>')

    lines.append('</svg>')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> None:
    repo_root = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(repo_root, "results"), exist_ok=True)
    os.makedirs(os.path.join(repo_root, "figures"), exist_ok=True)

    powers_metrics = compute_metrics(geometric_powers_counts(k_max=10000))
    collatz_counts, collatz_conv = collatz_counts_with_checkpoints(
        [1000, 5000, 10000, 25000, 50000]
    )
    collatz_metrics = compute_metrics(collatz_counts)
    kap4_metrics = compute_metrics(kaprekar_counts(width=4, sample_limit=10000))
    kap5_metrics = compute_metrics(kaprekar_counts(width=5, sample_limit=10000))
    kap6_metrics = compute_metrics(kaprekar_counts(width=6, sample_limit=10000))

    summary = {
        "geometric_2k_10000": powers_metrics,
        "collatz_n_50000": collatz_metrics,
        "collatz_convergence": collatz_conv,
        "kaprekar_w4": kap4_metrics,
        "kaprekar_w5_sample_10000": kap5_metrics,
        "kaprekar_w6_sample_10000": kap6_metrics,
    }

    with open(os.path.join(repo_root, "results", "benford_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    render_comparison_svg(
        os.path.join(repo_root, "figures", "benford_comparison.svg"),
        powers_metrics["expected"],
        powers_metrics["empirical"],
        collatz_metrics["empirical"],
        kap4_metrics["empirical"],
    )
    render_convergence_svg(
        os.path.join(repo_root, "figures", "collatz_mad_convergence.svg"),
        collatz_conv,
    )

    print("Summary written to results/benford_summary.json")
    print(f"2^k (k<10000): MAD={powers_metrics['mad']}, TVD={powers_metrics['tvd']}")
    print(f"Collatz (n<=50000): samples={collatz_metrics['total_samples']}, MAD={collatz_metrics['mad']}, TVD={collatz_metrics['tvd']}")
    print(f"Kaprekar w=4: samples={kap4_metrics['total_samples']}, MAD={kap4_metrics['mad']}, TVD={kap4_metrics['tvd']}")
    print(f"Kaprekar w=5: samples={kap5_metrics['total_samples']}, MAD={kap5_metrics['mad']}, TVD={kap5_metrics['tvd']}")
    print(f"Kaprekar w=6: samples={kap6_metrics['total_samples']}, MAD={kap6_metrics['mad']}, TVD={kap6_metrics['tvd']}")


if __name__ == "__main__":
    main()
