# Query Processing — DSA0502

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Tests](https://github.com/Jaswanth300/Query-Processing-DSA0502/actions/workflows/python.yml/badge.svg)](https://github.com/Jaswanth300/Query-Processing-DSA0502/actions/workflows/python.yml)
[![Course](https://img.shields.io/badge/Course-DSA0502-informational.svg)](#)

A structured, hands-on course repository for learning the principles behind database query processing. The examples implement core relational operators and cost-based planning concepts using only the Python standard library.

## Learning Objectives

By the end of this course, learners should be able to:

- Explain the stages of a database query lifecycle
- Describe logical and physical query plans
- Implement projection, selection, join, sorting, grouping, and aggregation
- Compare nested-loop and hash join strategies
- Apply selectivity and cardinality estimates
- Reason about algorithmic and memory costs
- Identify and apply basic query optimization techniques

## Repository Structure

```text
.
├── src/query_processing/   Core operator and optimizer implementations
├── examples/               Runnable demonstrations
├── tests/                  Unit tests
├── docs/                   Course and concept guides
├── data/                   Small example datasets
├── pyproject.toml          Package and test configuration
└── CONTRIBUTING.md         Contribution guidelines
```

## Quick Start

Python 3.10 or newer is required.

```bash
git clone https://github.com/Jaswanth300/Query-Processing-DSA0502.git
cd Query-Processing-DSA0502

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e .
python examples/demo.py
```

## Core Concepts

| Topic | Implementation |
|---|---|
| Relational selection | `filter_rows` |
| Projection | `project` |
| Nested-loop join | `nested_loop_join` |
| Hash join | `hash_join` |
| Sorting | `sort_rows` |
| Grouping and aggregation | `aggregate` |
| Distinct values | `distinct` |
| Cardinality estimation | `estimate_cardinality` |
| Join cost modeling | `estimate_join_cost` |
| Physical join selection | `choose_join_method` |

## Minimal Example

```python
from query_processing import filter_rows, project, nested_loop_join

students = [
    {"id": 1, "name": "Asha", "department": "CSE"},
    {"id": 2, "name": "Ravi", "department": "ECE"},
]

courses = [
    {"student_id": 1, "course": "Databases"},
]

cse_students = filter_rows(students, lambda row: row["department"] == "CSE")
names = project(cse_students, ["name"])
registrations = nested_loop_join(
    students,
    courses,
    left_key="id",
    right_key="student_id",
)

print(names)
print(registrations)
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Suggested Study Sequence

1. Read `docs/COURSE_GUIDE.md`
2. Run `examples/demo.py`
3. Review `src/query_processing/operators.py`
4. Use `tests/` to understand expected behavior
5. Complete the exercises in `docs/EXERCISES.md`

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and keep changes focused, documented, and tested.

## License

This project is licensed under the [MIT License](LICENSE).
