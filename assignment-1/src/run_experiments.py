"""Reproducible benchmark runner and plot generator for CSA1705 Assignment 1.

Runs:
1. Edge-case validation on N = 1,000 (start == goal, reachable, unreachable).
2. Scaling benchmarks across N in {1,000, 10,000, 100,000, 1,000,000} with
   5 timed repetitions per configuration plus a separate tracemalloc peak-heap
   measurement pass.
3. Day-4 Belief-State Design Challenge for k in {2, 4, 8}.
4. JSON export + 4 log-scale Matplotlib plots under ``results/``.

Author: Sabarinath (192524331)
Course: CSA1705 - Artificial Intelligence
"""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
import platform
import statistics
import sys
import time
import tracemalloc
from typing import Callable, Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from belief_state_search import run_day4_experiments
from hospital_graph import DEFAULT_SEED, HospitalFloorGraph
from search_algorithms import (
    SearchResult,
    breadth_first_search,
    iterative_deepening_search,
    uniform_cost_search,
)

RESULTS_DIR = SRC_DIR.parent / "results"
SCALES: List[Tuple[int, int]] = [
    (1_000, 6),
    (10_000, 8),
    (100_000, 10),
    (1_000_000, 12),
]
REPEATS = 5


def _measure_peak_memory_kb(fn: Callable[[], SearchResult]) -> float:
    """Measure peak Python heap allocation for one search invocation."""
    tracemalloc.start()
    try:
        fn()
        _current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return round(peak / 1024.0, 2)


def _run_edge_cases(graph_1k: HospitalFloorGraph, goal_1k: int) -> List[Dict[str, object]]:
    """Validate start==goal, reachable goal, and unreachable goal on N=1,000."""
    cases = [
        ("start_equals_goal", graph_1k.start_node),
        ("reachable_goal", goal_1k),
        ("unreachable_goal", graph_1k.isolated_node),
    ]
    rows: List[Dict[str, object]] = []
    for case_name, target in cases:
        for algo_name, fn in (
            ("BFS", lambda g=graph_1k, t=target: breadth_first_search(g, g.start_node, t)),
            ("UCS", lambda g=graph_1k, t=target: uniform_cost_search(g, g.start_node, t)),
            (
                "IDDFS",
                lambda g=graph_1k, t=target: iterative_deepening_search(
                    g, g.start_node, t, max_depth=g.tree_max_depth
                ),
            ),
        ):
            res = fn()
            entry = res.to_summary_dict()
            entry["case"] = case_name
            entry["goal"] = target
            rows.append(entry)
    return rows


def _run_benchmarks() -> Dict[str, object]:
    """Execute full scaling suite and edge-case tests."""
    scale_records: List[Dict[str, object]] = []
    edge_cases: List[Dict[str, object]] = []

    for num_nodes, target_depth in SCALES:
        print(f"\n[Scale N={num_nodes:,}] Building hospital graph...", flush=True)
        t_build = time.perf_counter()
        graph = HospitalFloorGraph(
            num_nodes=num_nodes,
            branching_factor=3,
            cross_edge_ratio=0.06,
            seed=DEFAULT_SEED,
        )
        build_seconds = time.perf_counter() - t_build
        goal, actual_depth = graph.select_goal_at_exact_depth(
            target_depth, fraction_in_layer=0.45
        )
        print(
            f"  Built in {build_seconds:.3f}s | edges={graph.metadata.num_undirected_edges:,} "
            f"(cross={graph.metadata.cross_corridor_edges:,}) | goal={goal} at depth={actual_depth}",
            flush=True,
        )

        if num_nodes == 1_000:
            edge_cases = _run_edge_cases(graph, goal)

        # Compute guaranteed optimal cost C* first using UCS.
        algo_runners: List[Tuple[str, Callable[[], SearchResult]]] = [
            ("BFS", lambda g=graph, t=goal: breadth_first_search(g, g.start_node, t)),
            ("UCS", lambda g=graph, t=goal: uniform_cost_search(g, g.start_node, t)),
            (
                "IDDFS",
                lambda g=graph, t=goal, d=actual_depth: iterative_deepening_search(
                    g, g.start_node, t, max_depth=d + 1
                ),
            ),
        ]

        algo_results: List[Dict[str, object]] = []
        optimal_cost: int | None = None
        min_hops: int | None = None

        # Collect timed runs (5 repeats per config)
        raw_by_algo: Dict[str, Tuple[SearchResult, List[float], float]] = {}
        for algo_name, runner in algo_runners:
            times: List[float] = []
            last_res: SearchResult | None = None
            for run_idx in range(REPEATS):
                res = runner()
                times.append(res.elapsed_seconds)
                last_res = res
                if run_idx == 0:
                    print(
                        f"  {algo_name:5s}: found={res.found} depth={res.depth} "
                        f"cost={res.cost}s gen={res.nodes_generated:,} "
                        f"exp={res.nodes_expanded:,} maxF={res.max_frontier:,} "
                        f"t0={res.elapsed_seconds:.5f}s",
                        flush=True,
                    )
            assert last_res is not None
            peak_kb = _measure_peak_memory_kb(runner)
            raw_by_algo[algo_name] = (last_res, times, peak_kb)

        optimal_cost = raw_by_algo["UCS"][0].cost
        min_hops = raw_by_algo["BFS"][0].depth

        for algo_name in ("BFS", "UCS", "IDDFS"):
            res, times, peak_kb = raw_by_algo[algo_name]
            mean_t = statistics.fmean(times)
            std_t = statistics.stdev(times) if len(times) > 1 else 0.0
            algo_results.append(
                {
                    "algorithm": algo_name,
                    "found": res.found,
                    "depth": res.depth,
                    "cost": res.cost,
                    "is_cost_optimal": res.cost == optimal_cost,
                    "is_min_hops": res.depth == min_hops,
                    "nodes_generated": res.nodes_generated,
                    "nodes_expanded": res.nodes_expanded,
                    "basic_ops": res.basic_ops,
                    "max_frontier": res.max_frontier,
                    "peak_memory_kb": peak_kb,
                    "mean_time_seconds": round(mean_t, 6),
                    "std_time_seconds": round(std_t, 6),
                    "min_time_seconds": round(min(times), 6),
                    "max_time_seconds": round(max(times), 6),
                    "runs_seconds": [round(x, 6) for x in times],
                }
            )

        scale_records.append(
            {
                "num_nodes": num_nodes,
                "goal_node": goal,
                "goal_depth": actual_depth,
                "optimal_cost": optimal_cost,
                "graph_build_seconds": round(build_seconds, 6),
                "metadata": asdict(graph.metadata),
                "algorithms": algo_results,
            }
        )

    return {
        "student": "Sabarinath",
        "register_number": "192524331",
        "course": "CSA1705 - Artificial Intelligence",
        "seed": DEFAULT_SEED,
        "repeats_per_config": REPEATS,
        "environment": {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "processor": platform.processor(),
        },
        "edge_cases_n1000": edge_cases,
        "benchmarks": scale_records,
    }


def _apply_style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "#ffffff",
            "axes.facecolor": "#f8fafc",
            "axes.edgecolor": "#cbd5e1",
            "axes.grid": True,
            "grid.color": "#e2e8f0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "font.size": 10,
            "axes.titlesize": 12.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
            "legend.frameon": True,
            "legend.facecolor": "#ffffff",
            "legend.edgecolor": "#cbd5e1",
        }
    )


def _generate_plots(
    bench_payload: Dict[str, object], day4_records: List[Dict[str, object]]
) -> None:
    """Create all four comparison plots in ``results/``."""
    _apply_style()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    palette = {"BFS": "#0f766e", "UCS": "#c2410c", "IDDFS": "#334155"}
    markers = {"BFS": "o", "UCS": "s", "IDDFS": "^"}
    linestyles = {"BFS": "-", "UCS": "--", "IDDFS": "-."}

    benchmarks: List[Dict[str, object]] = bench_payload["benchmarks"]  # type: ignore[assignment]
    sizes = [int(item["num_nodes"]) for item in benchmarks]

    def _series(metric_key: str) -> Dict[str, List[float]]:
        out: Dict[str, List[float]] = {"BFS": [], "UCS": [], "IDDFS": []}
        for rec in benchmarks:
            for row in rec["algorithms"]:  # type: ignore[union-attr]
                out[row["algorithm"]].append(float(row[metric_key]))
        return out

    # 1. Runtime comparison (log-log)
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    rt_data = _series("mean_time_seconds")
    for algo in ("BFS", "UCS", "IDDFS"):
        ax.plot(
            sizes,
            rt_data[algo],
            label=algo,
            color=palette[algo],
            marker=markers[algo],
            linestyle=linestyles[algo],
            linewidth=2.2,
            markersize=7.5,
        )
    for i, x in enumerate(sizes):
        vals = sorted(((rt_data[a][i], a) for a in ("BFS", "UCS", "IDDFS")))
        offsets = [(0, -14), (0, 8), (0, 18)] if i in (0, 1, 2) else [(0, -14), (0, 9), (0, 9)]
        for (y, algo), (dx, dy) in zip(vals, offsets):
            ax.annotate(
                f"{y:.3g}s",
                (x, y),
                textcoords="offset points",
                xytext=(dx, dy),
                ha="center",
                fontsize=7.5,
                color=palette[algo],
            )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(min(rt_data["BFS"]) * 0.45, max(rt_data["UCS"]) * 2.6)
    ax.set_xlabel("Hospital States (N, log scale)")
    ax.set_ylabel("Mean Execution Time (seconds, log scale)")
    ax.set_title("Execution Time Scaling: BFS vs UCS vs IDDFS\nSabarinath (192524331) | seed=192524331 | 5-run mean")
    ax.set_xticks(sizes)
    ax.set_xticklabels([f"{s:,}" for s in sizes])
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "runtime_comparison.png", dpi=160)
    plt.close(fig)

    # 2. Nodes generated comparison (log-log)
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    nd_data = _series("nodes_generated")
    for algo in ("BFS", "UCS", "IDDFS"):
        ax.plot(
            sizes,
            nd_data[algo],
            label=algo,
            color=palette[algo],
            marker=markers[algo],
            linestyle=linestyles[algo],
            linewidth=2.2,
            markersize=7.5,
        )
    for i, x in enumerate(sizes):
        vals = sorted(((nd_data[a][i], a) for a in ("BFS", "UCS", "IDDFS")))
        offsets = [(0, -14), (-22, 6) if i == 2 else (0, 7), (0, 17) if i in (0, 3) else (0, 9)]
        for (y, algo), (dx, dy) in zip(vals, offsets):
            ax.annotate(
                f"{int(y):,}",
                (x, y),
                textcoords="offset points",
                xytext=(dx, dy),
                ha="center",
                fontsize=7.5,
                color=palette[algo],
            )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(min(nd_data["BFS"]) * 0.45, max(nd_data["IDDFS"]) * 2.5)
    ax.set_xlabel("Hospital States (N, log scale)")
    ax.set_ylabel("Nodes Generated (count, log scale)")
    ax.set_title("Nodes Generated Scaling: BFS vs UCS vs IDDFS\nSabarinath (192524331) | seed=192524331")
    ax.set_xticks(sizes)
    ax.set_xticklabels([f"{s:,}" for s in sizes])
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "nodes_comparison.png", dpi=160)
    plt.close(fig)

    # 3. Memory comparison (dual panel: Max Frontier + Peak Python Heap KB)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.9))
    mf_data = _series("max_frontier")
    pk_data = _series("peak_memory_kb")
    for algo in ("BFS", "UCS", "IDDFS"):
        ax1.plot(
            sizes,
            mf_data[algo],
            label=algo,
            color=palette[algo],
            marker=markers[algo],
            linestyle=linestyles[algo],
            linewidth=2.1,
            markersize=7,
        )
        ax2.plot(
            sizes,
            pk_data[algo],
            label=algo,
            color=palette[algo],
            marker=markers[algo],
            linestyle=linestyles[algo],
            linewidth=2.1,
            markersize=7,
        )
    for ax, ylabel, title in (
        (ax1, "Max Frontier / Stack Depth (nodes, log)", "Frontier / Stack Memory Proxy"),
        (ax2, "Peak Traced Heap (KB, log)", "Peak Python Allocation (tracemalloc)"),
    ):
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("Hospital States (N, log scale)")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.set_xticks(sizes)
        ax.set_xticklabels([f"{s:,}" for s in sizes], fontsize=8.5)
        ax.legend()
    fig.suptitle(
        "Memory Scaling Comparison: BFS vs UCS vs IDDFS (Sabarinath | 192524331)",
        fontsize=12.5,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "memory_comparison.png", dpi=160)
    plt.close(fig)

    # 4. Day-4 Belief-State comparison (grouped log-scale bars)
    ks = [int(r["k"]) for r in day4_records]
    x_pos = list(range(len(ks)))
    width = 0.34
    s_gen = [int(r["sensorless"]["belief_states_generated"]) for r in day4_records]  # type: ignore[index]
    l_gen = [int(r["local_sensor"]["belief_states_generated"]) for r in day4_records]  # type: ignore[index]
    s_time = [max(1e-5, float(r["sensorless"]["elapsed_seconds"])) * 1000.0 for r in day4_records]  # type: ignore[index]
    l_time = [max(1e-5, float(r["local_sensor"]["elapsed_seconds"])) * 1000.0 for r in day4_records]  # type: ignore[index]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.9))
    b1 = ax1.bar([p - width / 2 for p in x_pos], s_gen, width, label="Sensorless (Conformant)", color="#b91c1c")
    b2 = ax1.bar([p + width / 2 for p in x_pos], l_gen, width, label="Local-Sensor + Belief", color="#0f766e")
    ax1.set_yscale("log")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels([f"k = {k}" for k in ks])
    ax1.set_ylabel("Belief States Generated (log scale)")
    ax1.set_title("Belief-Space Growth")
    ax1.legend()
    for bars in (b1, b2):
        for bar in bars:
            val = bar.get_height()
            ax1.annotate(
                f"{int(val):,}",
                (bar.get_x() + bar.get_width() / 2, val),
                textcoords="offset points",
                xytext=(0, 4),
                ha="center",
                fontsize=8,
            )

    b3 = ax2.bar([p - width / 2 for p in x_pos], s_time, width, label="Sensorless (Conformant)", color="#b91c1c")
    b4 = ax2.bar([p + width / 2 for p in x_pos], l_time, width, label="Local-Sensor + Belief", color="#0f766e")
    ax2.set_yscale("log")
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels([f"k = {k}" for k in ks])
    ax2.set_ylabel("Runtime (ms, log scale)")
    ax2.set_title("Planning Time")
    ax2.legend()
    for bars in (b3, b4):
        for bar in bars:
            val = bar.get_height()
            ax2.annotate(
                f"{val:.2f} ms",
                (bar.get_x() + bar.get_width() / 2, val),
                textcoords="offset points",
                xytext=(0, 4),
                ha="center",
                fontsize=8,
            )

    fig.suptitle(
        "Day-4 Belief-State Challenge: Sensorless vs Local-Sensor (Sabarinath | 192524331)",
        fontsize=12.5,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "day4_belief_comparison.png", dpi=160)
    plt.close(fig)


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    bench_payload = _run_benchmarks()
    print("\n[Day-4] Running belief-state localization benchmarks...", flush=True)
    day4_records = run_day4_experiments(ks=(2, 4, 8), seed=DEFAULT_SEED)
    for rec in day4_records:
        sl = rec["sensorless"]
        ls = rec["local_sensor"]
        print(
            f"  k={rec['k']}: sensorless gen={sl['belief_states_generated']:,} len={sl['plan_length']} "
            f"t={sl['elapsed_seconds']:.5f}s | local_sensor gen={ls['belief_states_generated']:,} "
            f"groups={ls['observation_groups']} len={ls['plan_length']} t={ls['elapsed_seconds']:.5f}s",
            flush=True,
        )

    day4_payload = {
        "student": "Sabarinath",
        "register_number": "192524331",
        "grid_size": "6x6 (36 junctions, 13 interior partitions)",
        "dock_node": 0,
        "seed": DEFAULT_SEED,
        "experiments": day4_records,
    }

    (RESULTS_DIR / "benchmark_results.json").write_text(
        json.dumps(bench_payload, indent=2), encoding="utf-8"
    )
    (RESULTS_DIR / "day4_results.json").write_text(
        json.dumps(day4_payload, indent=2), encoding="utf-8"
    )
    _generate_plots(bench_payload, day4_records)
    print(f"\nSaved JSON benchmarks and plots to: {RESULTS_DIR}", flush=True)


if __name__ == "__main__":
    main()
