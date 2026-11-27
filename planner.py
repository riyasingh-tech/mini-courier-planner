"""Integration layer: Sort -> Knapsack -> Dijkstra -> Nearest-Neighbour TSP."""
import json
from graph import Graph
from models import Parcel
from sorting import sort_parcels
from knapsack import knapsack
from tsp import nearest_neighbour_route


def load_dataset(path):
    with open(path) as f:
        data = json.load(f)
    g = Graph()
    for k, name in data["nodes"].items():
        g.add_node(int(k), name)
    for u, v, w in data["edges"]:
        g.add_edge(u, v, w)
    parcels = [Parcel(**p) for p in data["parcels"]]
    return g, parcels, data["depot"], data["capacity_kg"]


def plan_trip(graph, depot, parcels, capacity):
    """Plan ONE delivery trip. Returns a dict with every intermediate result."""
    ordered = sort_parcels(parcels)                              # Phase 2a
    best_value, chosen, dp = knapsack(ordered, capacity)         # Phase 2b
    dests = [p.dest for p in chosen]
    order, km, full_path = nearest_neighbour_route(graph, depot, dests)  # Phase 3
    return {"sorted": ordered, "value": best_value, "chosen": chosen,
            "dp": dp, "stop_order": order, "km": km, "full_path": full_path}


def plan_all_trips(graph, depot, parcels, capacity):
    """Keep planning trips until every deliverable parcel is assigned."""
    remaining = list(parcels)
    too_heavy = [p for p in remaining if p.weight > capacity]
    remaining = [p for p in remaining if p.weight <= capacity]
    trips = []
    while remaining:
        trip = plan_trip(graph, depot, remaining, capacity)
        if not trip["chosen"]:
            break
        trips.append(trip)
        taken = {p.pid for p in trip["chosen"]}
        remaining = [p for p in remaining if p.pid not in taken]
    return trips, too_heavy
