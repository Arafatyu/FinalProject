# tests/unit/test_reports.py
from types import SimpleNamespace

from app.reports import compute_stats


def calc(type_, inputs, result):
    return SimpleNamespace(type=type_, inputs=inputs, result=result)


def test_empty_returns_zeroed_stats():
    stats = compute_stats([])
    assert stats["total_calculations"] == 0
    assert stats["calculations_by_type"] == {}
    assert stats["average_operands"] == 0.0
    assert stats["average_result"] is None
    assert stats["most_used_type"] is None


def test_basic_stats():
    stats = compute_stats([
        calc("addition", [1, 2], 3),
        calc("addition", [1, 2, 3], 6),
        calc("multiplication", [2, 3], 6),
    ])
    assert stats["total_calculations"] == 3
    assert stats["calculations_by_type"] == {"addition": 2, "multiplication": 1}
    assert stats["average_operands"] == 2.3333
    assert stats["average_result"] == 5.0
    assert stats["min_result"] == 3
    assert stats["max_result"] == 6
    assert stats["most_used_type"] == "addition"


def test_ignores_missing_results():
    stats = compute_stats([calc("addition", [1, 2], None), calc("addition", [3, 4], 7)])
    assert stats["average_result"] == 7.0
    assert stats["min_result"] == 7


def test_negative_and_fractional_results():
    stats = compute_stats([calc("subtraction", [1, 5], -4), calc("division", [1, 4], 0.25)])
    assert stats["min_result"] == -4
    assert stats["max_result"] == 0.25
    assert stats["average_result"] == -1.875