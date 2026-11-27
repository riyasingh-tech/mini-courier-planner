"""Phase 2a - Parcel prioritisation using Merge Sort.

Why Merge Sort?
  * Guaranteed O(n log n) in best / average / worst case
    (Quick Sort degrades to O(n^2) on already-sorted inputs).
  * Stable: parcels with equal keys keep their original order.
  * Space: O(n) auxiliary.
"""


def priority_key(parcel):
    """Earlier deadline first; ties broken by higher priority first."""
    return (parcel.deadline, -parcel.priority)


def merge_sort(items, key=lambda x: x):
    """Return a new sorted list (ascending by `key`). Does not mutate input."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        # '<=' keeps the sort stable
        if key(left[i]) <= key(right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def bubble_sort(items, key=lambda x: x):
    """O(n^2) baseline - used only in Phase 4 to show why we avoid it."""
    arr = list(items)
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(n - i - 1):
            if key(arr[j]) > key(arr[j + 1]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr


def sort_parcels(parcels):
    """Sort parcels by delivery deadline (then priority)."""
    return merge_sort(parcels, key=priority_key)
