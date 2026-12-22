"""Simple cost and cardinality estimates for query-plan examples."""

from typing import Literal


def estimate_cardinality(
    input_cardinality: int,
    selectivity: float,
) -> int:
    """Estimate rows after a selection predicate."""
    if input_cardinality < 0:
        raise ValueError("Input cardinality cannot be negative")
    if not 0.0 <= selectivity <= 1.0:
        raise ValueError("Selectivity must be between 0 and 1")
    return max(0, round(input_cardinality * selectivity))


def estimate_join_cost(
    left_cardinality: int,
    right_cardinality: int,
    method: Literal["nested_loop", "hash"] = "nested_loop",
) -> int:
    """Estimate the I/O and comparison cost of an equi-join."""
    if left_cardinality < 0 or right_cardinality < 0:
        raise ValueError("Cardinality cannot be negative")

    if method == "nested_loop":
        return (left_cardinality * right_cardinality) + left_cardinality + right_cardinality
    if method == "hash":
        return left_cardinality + right_cardinality
    raise ValueError(f"Unknown join method: {method}")


def choose_join_method(
    left_cardinality: int,
    right_cardinality: int,
) -> Literal["nested_loop", "hash"]:
    """Choose the lower-cost join strategy for a simple cost model."""
    nested_loop_cost = estimate_join_cost(
        left_cardinality,
        right_cardinality,
        "nested_loop",
    )
    hash_cost = estimate_join_cost(
        left_cardinality,
        right_cardinality,
        "hash",
    )
    return "nested_loop" if nested_loop_cost < hash_cost else "hash"
