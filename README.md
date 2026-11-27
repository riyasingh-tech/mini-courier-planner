# Mini-Courier Planner
**Course:** Design & Analysis of Algorithms (ETCCDA302) — Capstone Assignment
**Language:** Python 3 (only `matplotlib` needed, and only for charts)

Given a list of parcels and a road network, the planner (1) prioritises parcels,
(2) picks the best set that fits in the van, (3) finds real road distances, and
(4) builds an ordered delivery route. It repeats until every parcel is assigned.

---

## How to run
```bash
pip install matplotlib          # only needed for benchmark.py
python main.py                  # demo on sample_data/small_city.json  (Phases 2 & 3)
python tests.py                 # correctness evidence                 (Phase 4)
python benchmark.py             # runtime tables + outputs/runtime_charts.png (Phase 4)
python main.py my_data.json     # run on your own dataset (same JSON format)
```

## Project structure
| File | Purpose |
|---|---|
| `models.py` | `Parcel` dataclass + knapsack value formula |
| `sorting.py` | Merge sort (used), bubble sort (baseline only) |
| `knapsack.py` | 0/1 knapsack DP with backtracking |
| `graph.py` | Adjacency-list graph, Dijkstra, path reconstruction |
| `tsp.py` | Distance matrix + Nearest-Neighbour TSP |
| `planner.py` | Integrates everything; multi-trip loop |
| `data_gen.py` | Random connected graphs / parcels for large tests |
| `tests.py`, `benchmark.py` | Phase 4 evidence |
| `sample_data/small_city.json` | 12 nodes, 10 parcels, 20 kg van |
| `outputs/` | Saved demo output, test results, benchmark table, chart |

---

## Phase 1 — Problem design & planning

**Problem.** A van leaves the depot, can carry at most *W* kg, and must deliver
parcels to customers on a road network, then return. Not everything fits, so we
must choose *what* to load, *in what order of urgency*, and *which route* to drive.

**Data design**
- **Parcel:** `pid, dest (graph node), weight (int kg), priority (1–5), deadline (hours)`
- **Value** of a parcel (knapsack profit) = `priority × 20 + max(0, 24 − deadline)` → urgent, high-priority parcels are worth more.
- **Graph:** undirected, weighted (km), adjacency list `{node: [(neighbour, km), …]}`. Node 0 = depot. Some nodes are junctions with no parcel.

**Pipeline**
```
 Parcels ──► MERGE SORT ──► 0/1 KNAPSACK DP ──► chosen parcels ──► their destinations
 (deadline,   O(n log n)     O(n·W)             for this trip            │
  priority)                                                              ▼
 Road graph ───────────────► DIJKSTRA from every stop ──► distance matrix
                              O(k (V+E) log V)                  │
                                                                ▼
                                            NEAREST-NEIGHBOUR TSP  O(k²)
                                                                │
                              ordered stops + full road path + km ◄┘
 Left-over parcels ──► repeat for Trip 2, Trip 3 … until none remain
```

**Why these techniques**
| Need | Algorithm | Reason |
|---|---|---|
| Order parcels | Merge sort | Guaranteed O(n log n), stable (ties keep input order) |
| Choose what to load | 0/1 knapsack (DP) | Parcels can't be split; greedy by value can be wrong, DP is optimal |
| Real distances | Dijkstra (min-heap) | Non-negative edge weights; handles junctions between customers |
| Visit order | Nearest-Neighbour | TSP is NP-hard; NN is a fast O(k²) approximation |

---

## Phase 2 — Prioritisation & box filling
Sample result (`outputs/demo_output.txt`):
- Sorted by deadline: P002 (2 h), P006 (3 h), P004 (4 h), P009 (6 h), P001 (8 h) …
- Trip 1 DP optimum = **517**, loading P002, P006, P004, P009, P001 = **17 / 20 kg**.
- The complete DP table is printed by `main.py`; the answer is `dp[n][W]`, and the chosen parcels are recovered by walking back through the table (a row differs from the one above ⇒ that parcel was taken).

## Phase 3 — Routing
Trip 1: `Depot → A → B → D → F → I → Depot`, full road path `0→1→2→4→5→8→11→8→6→0`, **32.5 km**.
Whole job: 3 trips, 10 parcels, **80.5 km**.

NN is a heuristic. Against brute-force optimal tours (7 stops, 15 random graphs, see `tests.py`) it was on average **7.9 % longer**, worst case **17.3 %** — typical for NN.

---

## Phase 4 — Testing & optimisation

### Correctness (`outputs/test_results.txt`)
- Merge sort == Python `sorted()` on several sizes (incl. 0 and 1 elements); stability verified.
- Knapsack DP == brute force over all subsets on 20 random instances.
- Dijkstra == Bellman-Ford on 10 random graphs.
- Route validity: every hop is a real road and the path length equals the reported km.

### Runtime (`outputs/benchmark_results.txt`, chart `outputs/runtime_charts.png`)
| Sorting, n = | 100 | 1000 | 4000 |
|---|---|---|---|
| Merge sort (ms) | 0.14 | 1.96 | 9.20 |
| Bubble sort (ms) | 0.67 | 74.1 | 1039 |

| Full pipeline (ms) | stops | sort | knapsack | route |
|---|---|---|---|---|
| Small (10 parcels, 12 nodes) | 4 | 0.01 | 0.03 | 0.04 |
| Medium (200 parcels, 300 nodes) | 16 | 0.26 | 3.46 | 4.29 |
| Large (2000 parcels, 1500 nodes) | 16 | 3.81 | 36.97 | 34.49 |

*(Timings vary by machine; re-run `benchmark.py` and paste your own numbers/screenshots.)*

**Observations**
- Bubble sort grows quadratically (4× the input ⇒ ~14× the time); merge sort grows almost linearly. Python's built-in `sorted()` (Timsort, written in C) is still ~10× faster than my pure-Python merge sort, which is expected.
- Knapsack time doubles when either *n* or *W* doubles — the O(n·W) behaviour.
- Dijkstra scales near-linearly with graph size thanks to the heap.
- For large inputs the **knapsack and route-building** steps dominate; sorting is negligible.

### Suggested future optimisations
1. **Route step:** instead of running Dijkstra from *every* stop, stop early once all stops are settled; cache distance matrices between trips.
2. **Better TSP:** apply **2-opt** after Nearest-Neighbour (usually cuts most of the 8–17 % excess), or use Held-Karp for ≤ 15 stops.
3. **Knapsack:** the value-only 1-D array version (already in `knapsack_value_only`) cuts memory from O(nW) to O(W); use NumPy to vectorise the inner loop.
4. **Multi-trip planning:** cluster parcels by area before packing so one trip serves nearby customers (less backtracking, e.g. Trip 3 above drives 0→E→H→E→0).
5. **Time windows:** the current model only uses deadlines for sorting/value; a real planner would check arrival times against them.

### Assumptions & limitations
Weights are integers (needed for the DP table); one van; travel time is not modelled (only distance); NN starts from the depot so quality depends on layout.

---

## Phase 5 — Viva cheat-sheet
| Question | Answer |
|---|---|
| Complexity of each step? | Sort O(n log n) time, O(n) space · Knapsack O(nW) time and space (O(W) space-optimised) · Dijkstra O((V+E) log V) · NN-TSP O(k²) after k Dijkstra runs |
| Why not quicksort? | Worst case O(n²); merge sort is stable and always O(n log n) |
| Why is greedy wrong for knapsack? | Picking highest value-per-kg first can leave unusable space; DP checks all combinations implicitly |
| Why Dijkstra and not BFS? | Edges have different km weights |
| Why does Dijkstra fail with negative edges? | It assumes a settled node can't be improved later |
| Is NN optimal? | No — greedy, no guarantee in general (can be arbitrarily bad on general graphs; fine in practice) |
| What if a parcel is heavier than the van? | `plan_all_trips` reports it as undeliverable instead of looping forever |
