"""Small relational query operators implemented as in-memory pipelines."""

from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping
from typing import Any

Row = dict[str, Any]
Relation = list[Row]


def project(rows: Iterable[Mapping[str, Any]], columns: Iterable[str]) -> Relation:
    """Return only the requested columns from each row."""
    column_names = list(columns)
    if not column_names:
        raise ValueError("At least one output column is required")

    result: Relation = []
    for row in rows:
        missing = [name for name in column_names if name not in row]
        if missing:
            raise KeyError(f"Missing column(s): {', '.join(missing)}")
        result.append({name: row[name] for name in column_names})
    return result


def filter_rows(
    rows: Iterable[Mapping[str, Any]],
    predicate: Callable[[Mapping[str, Any]], bool],
) -> Relation:
    """Return rows for which predicate is true."""
    return [dict(row) for row in rows if predicate(row)]


def nested_loop_join(
    left: Iterable[Mapping[str, Any]],
    right: Iterable[Mapping[str, Any]],
    left_key: str,
    right_key: str,
) -> Relation:
    """Join two relations using the nested-loop join strategy."""
    left_rows = [dict(row) for row in left]
    right_rows = [dict(row) for row in right]
    result: Relation = []

    for left_row in left_rows:
        if left_key not in left_row:
            raise KeyError(f"Missing join column: {left_key}")
        for right_row in right_rows:
            if right_key not in right_row:
                raise KeyError(f"Missing join column: {right_key}")
            if left_row[left_key] == right_row[right_key]:
                result.append(_merge_rows(left_row, right_row))
    return result


def hash_join(
    left: Iterable[Mapping[str, Any]],
    right: Iterable[Mapping[str, Any]],
    left_key: str,
    right_key: str,
) -> Relation:
    """Join two relations using a hash table for the smaller input."""
    left_rows = [dict(row) for row in left]
    right_rows = [dict(row) for row in right]

    if len(left_rows) <= len(right_rows):
        build_rows, probe_rows = left_rows, right_rows
        build_key, probe_key = left_key, right_key
        left_build = True
    else:
        build_rows, probe_rows = right_rows, left_rows
        build_key, probe_key = right_key, left_key
        left_build = False

    buckets: dict[Any, Relation] = defaultdict(list)
    for row in build_rows:
        if build_key not in row:
            raise KeyError(f"Missing join column: {build_key}")
        buckets[row[build_key]].append(row)

    result: Relation = []
    for probe_row in probe_rows:
        if probe_key not in probe_row:
            raise KeyError(f"Missing join column: {probe_key}")
        for build_row in buckets.get(probe_row[probe_key], []):
            if left_build:
                result.append(_merge_rows(build_row, probe_row))
            else:
                result.append(_merge_rows(probe_row, build_row))
    return result


def _merge_rows(left: Mapping[str, Any], right: Mapping[str, Any]) -> Row:
    merged = dict(left)
    for column, value in right.items():
        if column in merged and merged[column] != value:
            merged[f"right_{column}"] = value
        elif column not in merged:
            merged[column] = value
    return merged


def sort_rows(
    rows: Iterable[Mapping[str, Any]],
    column: str,
    reverse: bool = False,
) -> Relation:
    """Return rows sorted by one column."""
    copied = [dict(row) for row in rows]
    for row in copied:
        if column not in row:
            raise KeyError(f"Missing sort column: {column}")
    return sorted(copied, key=lambda row: row[column], reverse=reverse)


def limit_rows(rows: Iterable[Mapping[str, Any]], count: int) -> Relation:
    """Return at most count rows."""
    if count < 0:
        raise ValueError("Limit count cannot be negative")
    return [dict(row) for _, row in zip(range(count), rows)]


def distinct(rows: Iterable[Mapping[str, Any]], columns: Iterable[str]) -> Relation:
    """Return distinct rows over the requested columns."""
    column_names = tuple(columns)
    if not column_names:
        raise ValueError("At least one column is required")

    seen: set[tuple[Any, ...]] = set()
    result: Relation = []
    for row in rows:
        missing = [name for name in column_names if name not in row]
        if missing:
            raise KeyError(f"Missing column(s): {', '.join(missing)}")
        key = tuple(row[name] for name in column_names)
        if key not in seen:
            seen.add(key)
            result.append({name: row[name] for name in column_names})
    return result


def aggregate(
    rows: Iterable[Mapping[str, Any]],
    group_by: Iterable[str] = (),
    aggregates: Mapping[str, str] | None = None,
) -> Relation:
    """Group rows and calculate simple named aggregates.

    Supported aggregates: count, count_non_null, sum, avg, min, max.
    """
    group_columns = tuple(group_by)
    aggregate_specs = dict(aggregates or {})
    grouped: dict[tuple[Any, ...], Relation] = defaultdict(list)

    for row in rows:
        missing = [name for name in group_columns if name not in row]
        if missing:
            raise KeyError(f"Missing column(s): {', '.join(missing)}")
        key = tuple(row[name] for name in group_columns)
        grouped[key].append(dict(row))

    if not group_columns and not grouped:
        grouped[()] = []

    result: Relation = []
    for key, members in grouped.items():
        output: Row = {
            name: value
            for name, value in zip(group_columns, key)
        }
        for output_name, spec in aggregate_specs.items():
            try:
                column, operation = spec.rsplit(":", 1)
            except ValueError as error:
                raise ValueError(
                    "Aggregate specs must use '<column>:<operation>' format"
                ) from error

            if operation not in {"count", "count_non_null", "sum", "avg", "min", "max"}:
                raise ValueError(f"Unsupported aggregate operation: {operation}")

            if operation == "count":
                value: Any = len(members)
            else:
                values = [member[column] for member in members if member.get(column) is not None]
                if operation == "count_non_null":
                    value = len(values)
                elif not values:
                    value = None
                elif operation == "sum":
                    value = sum(values)
                elif operation == "avg":
                    value = sum(values) / len(values)
                elif operation == "min":
                    value = min(values)
                else:
                    value = max(values)
            output[output_name] = value
        result.append(output)
    return result
