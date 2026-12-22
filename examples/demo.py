"""Runnable query-processing demonstration."""

from query_processing import (
    aggregate,
    choose_join_method,
    estimate_cardinality,
    filter_rows,
    hash_join,
    nested_loop_join,
    project,
    sort_rows,
)


students = [
    {"id": 1, "name": "Asha", "department": "CSE", "marks": 91},
    {"id": 2, "name": "Ravi", "department": "ECE", "marks": 84},
    {"id": 3, "name": "Meera", "department": "CSE", "marks": 88},
    {"id": 4, "name": "Kiran", "department": "MECH", "marks": 76},
]

registrations = [
    {"student_id": 1, "course": "Databases"},
    {"student_id": 1, "course": "Algorithms"},
    {"student_id": 3, "course": "Databases"},
]


def main() -> None:
    cse_students = filter_rows(
        students,
        lambda row: row["department"] == "CSE",
    )
    print("CSE students:")
    print(project(cse_students, ["name", "marks"]))

    print("\nNested-loop join:")
    print(nested_loop_join(students, registrations, "id", "student_id"))

    print("\nHash join:")
    print(hash_join(students, registrations, "id", "student_id"))

    print("\nDepartment averages:")
    print(
        aggregate(
            students,
            group_by=["department"],
            aggregates={"student_count": "id:count", "average_marks": "marks:avg"},
        )
    )

    print("\nTop marks:")
    print(project(sort_rows(students, "marks", reverse=True), ["name", "marks"])[:3])

    print("\nCost model:")
    print("Estimated CSE rows:", estimate_cardinality(len(students), 0.5))
    print("Chosen join method:", choose_join_method(10000, 1200))


if __name__ == "__main__":
    main()
