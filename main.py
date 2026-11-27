"""Mini-Courier Planner - demo on the small sample dataset.

Run:  python main.py [path_to_dataset.json]
"""
import sys
from planner import load_dataset, plan_all_trips


def show_parcels(title, parcels):
    print(f"\n{title}")
    print(f"  {'ID':<6}{'Dest':<6}{'Wt(kg)':<8}{'Prio':<6}{'Deadline(h)':<12}{'Value':<6}")
    for p in parcels:
        print(f"  {p.pid:<6}{p.dest:<6}{p.weight:<8}{p.priority:<6}{p.deadline:<12}{p.value:<6}")


def show_dp_table(parcels, dp, capacity):
    print("\n  DP table (rows = parcels considered, cols = capacity 0..%d):" % capacity)
    print("  " + "cap".rjust(8) + "".join(f"{w:>4}" for w in range(capacity + 1)))
    print("  " + "none".rjust(8) + "".join(f"{v:>4}" for v in dp[0]))
    for i, row in enumerate(dp[1:], 1):
        print("  " + parcels[i - 1].pid.rjust(8) + "".join(f"{v:>4}" for v in row))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_data/small_city.json"
    graph, parcels, depot, capacity = load_dataset(path)

    print("=" * 70)
    print(" MINI-COURIER PLANNER")
    print("=" * 70)
    print(f"Dataset : {path}")
    print(f"Graph   : {graph.num_nodes()} nodes, {graph.num_edges()} roads")
    print(f"Parcels : {len(parcels)}   Van capacity: {capacity} kg   Depot: {graph.label(depot)}")
    show_parcels("INPUT PARCELS (unsorted)", parcels)

    trips, too_heavy = plan_all_trips(graph, depot, parcels, capacity)

    for t_no, trip in enumerate(trips, 1):
        print("\n" + "-" * 70)
        print(f" TRIP {t_no}")
        print("-" * 70)
        if t_no == 1:
            show_parcels("PHASE 2a - Parcels sorted by deadline (Merge Sort)", trip["sorted"])
            show_dp_table(trip["sorted"], trip["dp"], capacity)
        load = sum(p.weight for p in trip["chosen"])
        show_parcels(f"PHASE 2b - Parcels loaded (DP optimum value = {trip['value']}, "
                     f"load = {load}/{capacity} kg)", trip["chosen"])

        names = " -> ".join(graph.label(n) for n in trip["stop_order"])
        print(f"\nPHASE 3 - Delivery stop order (Nearest-Neighbour TSP):\n  {names}")
        print("  Full road path (via Dijkstra):\n  " +
              " -> ".join(str(n) for n in trip["full_path"]))
        print(f"  Total route length: {trip['km']:.1f} km")

    if too_heavy:
        print("\nWARNING: parcels heavier than the van, cannot be delivered:",
              ", ".join(p.pid for p in too_heavy))

    total_km = sum(t["km"] for t in trips)
    print("\n" + "=" * 70)
    print(f" SUMMARY: {len(trips)} trip(s), {sum(len(t['chosen']) for t in trips)} parcels, "
          f"{total_km:.1f} km total")
    print("=" * 70)


if __name__ == "__main__":
    main()
