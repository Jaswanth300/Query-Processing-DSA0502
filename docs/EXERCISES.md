# Practice Exercises

Complete these exercises in small, testable increments.

## Exercise 1: Selection

Write a predicate that selects all students with marks greater than or equal to 85.

## Exercise 2: Projection

Project only `name` and `department` from the CSE student relation.

## Exercise 3: Join Output

Use `nested_loop_join` and `hash_join` on the student and registration datasets. Compare the returned row counts and explain whether column order differs.

## Exercise 4: Aggregation

Calculate the maximum marks for each department.

## Exercise 5: Cost Comparison

Calculate nested-loop and hash costs for the following relations:

| Left rows | Right rows |
|---:|---:|
| 100 | 100 |
| 10,000 | 100 |
| 10,000 | 10,000 |

Identify when the hash join model becomes preferable.

## Exercise 6: Extension

Add support for a sort-merge join and tests covering:

- Empty inputs
- Duplicate join keys
- Missing join keys
- Composite join keys
