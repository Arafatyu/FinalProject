# app/reports.py
"""Pure logic for computing usage statistics from a user's calculations."""
from collections import Counter
from typing import Any, Dict, Iterable


def compute_stats(calculations: Iterable[Any]) -> Dict[str, Any]:
    """
    Summarise calculations. Each item needs .type, .inputs and .result,
    so this works with SQLAlchemy models and with simple test objects.
    """
    calcs = list(calculations)
    total = len(calcs)

    if total == 0:
        return {
            "total_calculations": 0,
            "calculations_by_type": {},
            "average_operands": 0.0,
            "average_result": None,
            "min_result": None,
            "max_result": None,
            "most_used_type": None,
        }

    by_type = Counter(c.type for c in calcs)
    operand_counts = [len(c.inputs or []) for c in calcs]
    results = [c.result for c in calcs if c.result is not None]

    return {
        "total_calculations": total,
        "calculations_by_type": dict(by_type),
        "average_operands": round(sum(operand_counts) / total, 4),
        "average_result": round(sum(results) / len(results), 4) if results else None,
        "min_result": min(results) if results else None,
        "max_result": max(results) if results else None,
        "most_used_type": by_type.most_common(1)[0][0],
    }