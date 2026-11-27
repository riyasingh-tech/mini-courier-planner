"""Phase 3a - Road network + Dijkstra's shortest path.

Graph is an undirected weighted graph stored as an adjacency list.
Dijkstra with a binary heap runs in O((V + E) log V).
"""
import heapq


class Graph:
    def __init__(self):
        self.adj = {}          # node -> list of (neighbour, distance_km)
        self.names = {}        # node -> human-readable label

    def add_node(self, node, name=None):
        self.adj.setdefault(node, [])
        if name:
            self.names[node] = name

    def add_edge(self, u, v, dist):
        self.add_node(u); self.add_node(v)
        self.adj[u].append((v, dist))
        self.adj[v].append((u, dist))

    def label(self, node):
        return self.names.get(node, str(node))

    def num_nodes(self):
        return len(self.adj)

    def num_edges(self):
        return sum(len(v) for v in self.adj.values()) // 2


def dijkstra(graph, source):
    """Return (dist, prev) dictionaries for shortest paths from `source`."""
    dist = {node: float("inf") for node in graph.adj}
    prev = {node: None for node in graph.adj}
    dist[source] = 0
    heap = [(0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                      # stale heap entry
        for v, w in graph.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def reconstruct_path(prev, source, target):
    """Walk the `prev` map backwards to build source -> target path."""
    path, node = [], target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path if path and path[0] == source else []
