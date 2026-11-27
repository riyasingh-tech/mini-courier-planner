"""Phase 2b - Box filling with 0/1 Knapsack (Dynamic Programming).

Each parcel is either loaded on the van or left for a later trip (0/1).
Goal: maximise total parcel value without exceeding the van capacity.

Time  : O(n * W)      Space: O(n * W)   (full table kept so we can backtrack)
"""


def knapsack(parcels, capacity):
    """Return (best_value, chosen_parcels, dp_table)."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                      # skip parcel i
            if p.weight <= w:                            # or take it
                dp[i][w] = max(dp[i][w], dp[i - 1][w - p.weight] + p.value)

    # Backtrack through the table to recover WHICH parcels were chosen
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_value_only(parcels, capacity):
    """Space-optimised O(W) version - used for large benchmark runs."""
    dp = [0] * (capacity + 1)
    for p in parcels:
        for w in range(capacity, p.weight - 1, -1):
            dp[w] = max(dp[w], dp[w - p.weight] + p.value)
    return dp[capacity]
