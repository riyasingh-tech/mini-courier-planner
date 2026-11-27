"""Phase 4 - runtime tests and charts.  Run:  python benchmark.py"""
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_gen import generate_graph, generate_parcels
from sorting import merge_sort, bubble_sort, priority_key
from knapsack import knapsack_value_only
from graph import dijkstra
from tsp import nearest_neighbour_route


def timeit(fn, repeat=3):
    """Best-of-`repeat` wall-clock time in milliseconds."""
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter(); fn()
        best = min(best, time.perf_counter() - t)
    return best * 1000


def bench_sorting():
    sizes = [100, 500, 1000, 2000, 4000]
    res = {"Merge sort": [], "Bubble sort": [], "Python sorted()": []}
    for n in sizes:
        ps = generate_parcels(n, 50)
        res["Merge sort"].append(timeit(lambda: merge_sort(ps, priority_key)))
        res["Bubble sort"].append(timeit(lambda: bubble_sort(ps, priority_key), repeat=1))
        res["Python sorted()"].append(timeit(lambda: sorted(ps, key=priority_key)))
    return sizes, res


def bench_knapsack():
    sizes = [50, 100, 200, 400, 800]
    caps = [100, 200]
    res = {c: [] for c in caps}
    for c in caps:
        for n in sizes:
            ps = generate_parcels(n, 50)
            res[c].append(timeit(lambda: knapsack_value_only(ps, c), repeat=2))
    return sizes, res


def bench_dijkstra():
    sizes = [100, 500, 1000, 2500, 5000]
    times = []
    for v in sizes:
        g = generate_graph(v)
        times.append(timeit(lambda: dijkstra(g, 0)))
    return sizes, times


def bench_pipeline():
    """Small / medium / large datasets - time every major step."""
    configs = [("Small\n(10 parcels, 12 nodes)", 10, 12, 20),
               ("Medium\n(200 parcels, 300 nodes)", 200, 300, 100),
               ("Large\n(2000 parcels, 1500 nodes)", 2000, 1500, 100)]
    rows = []
    for label, n, v, cap in configs:
        g = generate_graph(v); ps = generate_parcels(n, v)
        t_sort = timeit(lambda: merge_sort(ps, priority_key))
        ordered = merge_sort(ps, priority_key)
        t_knap = timeit(lambda: knapsack_value_only(ordered, cap), repeat=2)
        # route for one van-load (~ the stops a van could really carry)
        stops = list({p.dest for p in ordered[: max(5, cap // 6)]})
        t_route = timeit(lambda: nearest_neighbour_route(g, 0, stops), repeat=2)
        rows.append((label, len(stops), t_sort, t_knap, t_route))
    return rows


def main():
    print("Running benchmarks (takes ~30-60 s)...\n")
    s_sizes, s_res = bench_sorting()
    k_sizes, k_res = bench_knapsack()
    d_sizes, d_times = bench_dijkstra()
    rows = bench_pipeline()

    print("SORTING (ms)       n: " + "  ".join(f"{n:>7}" for n in s_sizes))
    for k, v in s_res.items():
        print(f"  {k:<18}   " + "  ".join(f"{x:7.2f}" for x in v))
    print("\nKNAPSACK (ms)      n: " + "  ".join(f"{n:>7}" for n in k_sizes))
    for c, v in k_res.items():
        print(f"  capacity={c:<9}   " + "  ".join(f"{x:7.2f}" for x in v))
    print("\nDIJKSTRA (ms)      V: " + "  ".join(f"{n:>7}" for n in d_sizes))
    print(f"  {'single source':<18}   " + "  ".join(f"{x:7.2f}" for x in d_times))
    print("\nFULL PIPELINE (ms)")
    print(f"  {'Dataset':<34}{'stops':>6}{'sort':>10}{'knapsack':>10}{'route':>10}")
    for label, k, a, b, c in rows:
        print(f"  {label.replace(chr(10), ' '):<34}{k:>6}{a:>10.2f}{b:>10.2f}{c:>10.2f}")

    # ---- charts ----
    fig, ax = plt.subplots(2, 2, figsize=(12, 9))
    a = ax[0][0]
    for name, v in s_res.items():
        a.plot(s_sizes, v, marker="o", label=name)
    a.set(title="Sorting: runtime vs input size", xlabel="Number of parcels (n)",
          ylabel="Time (ms)"); a.legend(); a.grid(alpha=.3)

    a = ax[0][1]
    for c, v in k_res.items():
        a.plot(k_sizes, v, marker="o", label=f"capacity W={c}")
    a.set(title="0/1 Knapsack DP: runtime vs n  (O(nW))", xlabel="Number of parcels (n)",
          ylabel="Time (ms)"); a.legend(); a.grid(alpha=.3)

    a = ax[1][0]
    a.plot(d_sizes, d_times, marker="o", color="tab:green")
    a.set(title="Dijkstra (heap): runtime vs graph size", xlabel="Number of nodes (V)",
          ylabel="Time (ms)"); a.grid(alpha=.3)

    a = ax[1][1]
    labels = [r[0] for r in rows]
    x = range(len(rows)); w = 0.26
    a.bar([i - w for i in x], [r[2] for r in rows], w, label="Merge sort")
    a.bar(list(x), [r[3] for r in rows], w, label="Knapsack DP")
    a.bar([i + w for i in x], [r[4] for r in rows], w, label="Route (Dijkstra + NN)")
    a.set_xticks(list(x)); a.set_xticklabels(labels, fontsize=8)
    a.set(title="Pipeline steps by dataset size (log scale)", ylabel="Time (ms)")
    a.set_yscale("log"); a.legend(); a.grid(alpha=.3, axis="y")

    plt.tight_layout()
    plt.savefig("outputs/runtime_charts.png", dpi=130)
    print("\nSaved chart -> outputs/runtime_charts.png")


if __name__ == "__main__":
    main()
