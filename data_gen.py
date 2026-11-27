"""Random dataset generator (connected graph + parcels) for testing."""
import random
from graph import Graph
from models import Parcel


def generate_graph(num_nodes, extra_edges_factor=2, seed=42):
    """Connected random graph: a random spanning tree + extra edges."""
    rng = random.Random(seed)
    g = Graph()
    g.add_node(0, "Depot")
    for v in range(1, num_nodes):
        g.add_node(v, f"Node {v}")
        u = rng.randrange(0, v)                       # guarantees connectivity
        g.add_edge(u, v, round(rng.uniform(1, 10), 1))
    for _ in range(num_nodes * extra_edges_factor):
        u, v = rng.sample(range(num_nodes), 2)
        g.add_edge(u, v, round(rng.uniform(1, 10), 1))
    return g


def generate_parcels(n, num_nodes, seed=42):
    rng = random.Random(seed)
    return [
        Parcel(pid=f"P{i:05d}",
               dest=rng.randrange(1, num_nodes),
               weight=rng.randint(1, 15),
               priority=rng.randint(1, 5),
               deadline=rng.randint(1, 72))
        for i in range(1, n + 1)
    ]
