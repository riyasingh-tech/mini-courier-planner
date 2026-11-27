"""Data models for the Mini-Courier Planner."""
from dataclasses import dataclass


@dataclass
class Parcel:
    """A parcel to be delivered.

    Attributes
    ----------
    pid       : unique parcel id, e.g. "P001"
    dest      : id of the delivery node in the road graph
    weight    : weight in kg (integer, needed for the knapsack table)
    priority  : 1 (low) .. 5 (express)
    deadline  : hours from now by which it must be delivered
    """
    pid: str
    dest: int
    weight: int
    priority: int
    deadline: int

    @property
    def value(self) -> int:
        """Knapsack 'value' = how much we want this parcel on the van.

        Priority dominates; urgent deadlines add a bonus (max 24 pts).
        """
        urgency_bonus = max(0, 24 - self.deadline)
        return self.priority * 20 + urgency_bonus
