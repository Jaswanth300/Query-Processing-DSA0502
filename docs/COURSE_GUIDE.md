# Course Guide

## 1. Query Processing Lifecycle

A database query usually passes through the following stages:

1. **Parsing** — convert SQL text into a syntax tree
2. **Validation** — resolve tables and columns
3. **Logical planning** — represent operations independent of implementation
4. **Optimization** — estimate costs and select a physical plan
5. **Execution** — evaluate the plan and return rows

## 2. Logical and Physical Operators

A logical plan describes *what* the query should accomplish. A physical plan describes *how* to accomplish it.

Examples:

- Logical selection: `filter(department = "CSE")`
- Physical selection: table scan plus predicate test
- Logical join: `students JOIN courses`
- Physical join: nested-loop join or hash join

## 3. Pushdown and Reduction

Selection and projection should happen as early as possible when they reduce work safely. This is known as **predicate pushdown** and **projection pushdown**.

## 4. Cardinality and Selectivity

Cardinality is the estimated number of rows produced by an operation.

```text
estimated cardinality = input cardinality × predicate selectivity
```

Selectivity is between `0` and `1`. Real systems estimate it using statistics, histograms, indexes, and assumptions.

## 5. Join Strategies

| Strategy | Typical Strength | Typical Weakness |
|---|---|---|
| Nested-loop join | Simple and flexible | Expensive for large inputs |
| Hash join | Fast for large equi-joins | Needs memory for the hash table |
| Sort-merge join | Useful for sorted inputs | Sorting and merge overhead |

## 6. Complexity

For relations with `N` and `M` rows:

- Nested-loop join: approximately `O(N × M)` comparisons
- Hash join: approximately `O(N + M)` for a hash table plus probes
- Sorting: approximately `O(N log N)`

## 7. Practice Checklist

- Trace the project `→ filter` pipeline
- Compare filter-before-project and project-before-filter
- Predict nested-loop and hash join costs
- Identify when a hash join is not applicable
- Explain why cardinality estimates can be inaccurate
