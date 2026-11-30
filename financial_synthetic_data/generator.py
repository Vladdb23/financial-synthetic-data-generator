"""Generate a dated ledger using integer cents and a private random stream."""
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from typing import Optional


@dataclass(frozen=True)
class Transaction:
    identifier: str
    day: date
    direction: str
    category: str
    cents: int


CATEGORIES = {
    "Receipt": ("Product sales", "Service income", "Reimbursement"),
    "Payment": ("Supplies", "Utilities", "Equipment"),
}


def generate(count: int, start: date, end: date, seed: Optional[int] = None):
    """Return transactions in posting order, including both date boundaries."""
    if count < 0:
        raise ValueError("count must be non-negative")
    if end < start:
        raise ValueError("end must be on or after start")
    rng = Random(seed)
    span = (end - start).days
    days = sorted(rng.randint(0, span) for _ in range(count))
    result = []
    for index, offset in enumerate(days, 1):
        direction = rng.choice(tuple(CATEGORIES))
        category = rng.choice(CATEGORIES[direction])
        amount = rng.randint(1, 999999)
        result.append(Transaction(
            f"SYN-{index:06d}", start + timedelta(days=offset), direction,
            category, amount if direction == "Receipt" else -amount,
        ))
    return result
