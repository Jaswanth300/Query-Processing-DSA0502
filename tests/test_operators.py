import unittest

from query_processing import (
    aggregate,
    distinct,
    filter_rows,
    hash_join,
    limit_rows,
    nested_loop_join,
    project,
    sort_rows,
)


class OperatorTests(unittest.TestCase):
    def setUp(self):
        self.students = [
            {"id": 1, "name": "Asha", "department": "CSE", "marks": 91},
            {"id": 2, "name": "Ravi", "department": "ECE", "marks": 84},
            {"id": 3, "name": "Meera", "department": "CSE", "marks": 88},
        ]

    def test_project_select_and_limit(self):
        selected = filter_rows(
            self.students,
            lambda row: row["department"] == "CSE",
        )
        selected = project(selected, ["name", "marks"])
        self.assertEqual(
            limit_rows(selected, 1),
            [{"name": "Asha", "marks": 91}],
        )

    def test_nested_loop_join(self):
        courses = [{"student_id": 1, "course": "Databases"}]
        joined = nested_loop_join(
            self.students,
            courses,
            left_key="id",
            right_key="student_id",
        )
        self.assertEqual(len(joined), 1)
        self.assertEqual(joined[0]["course"], "Databases")

    def test_hash_join_matches_nested_loop_join(self):
        courses = [
            {"student_id": 1, "course": "Databases"},
            {"student_id": 3, "course": "Algorithms"},
        ]
        nested = nested_loop_join(
            self.students,
            courses,
            "id",
            "student_id",
        )
        hashed = hash_join(
            self.students,
            courses,
            "id",
            "student_id",
        )
        self.assertCountEqual(nested, hashed)

    def test_sort_and_distinct(self):
        sorted_rows = sort_rows(self.students, "marks", reverse=True)
        self.assertEqual(sorted_rows[0]["name"], "Asha")
        departments = distinct(self.students, ["department"])
        self.assertEqual(len(departments), 2)

    def test_aggregate(self):
        grouped = aggregate(
            self.students,
            group_by=["department"],
            aggregates={
                "count": "id:count",
                "average": "marks:avg",
            },
        )
        cse = next(row for row in grouped if row["department"] == "CSE")
        self.assertEqual(cse["count"], 2)
        self.assertEqual(cse["average"], 89.5)

    def test_global_aggregate_on_empty_input(self):
        grouped = aggregate(
            [],
            aggregates={
                "count": "id:count",
                "average": "marks:avg",
                "maximum": "marks:max",
            },
        )
        self.assertEqual(
            grouped,
            [{"count": 0, "average": None, "maximum": None}],
        )


if __name__ == "__main__":
    unittest.main()
