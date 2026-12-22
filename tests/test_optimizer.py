import unittest

from query_processing import (
    choose_join_method,
    estimate_cardinality,
    estimate_join_cost,
)


class OptimizerTests(unittest.TestCase):
    def test_estimate_cardinality(self):
        self.assertEqual(estimate_cardinality(1000, 0.25), 250)
        self.assertEqual(estimate_cardinality(1000, 0.0), 0)

    def test_invalid_cardinality_inputs(self):
        with self.assertRaises(ValueError):
            estimate_cardinality(-1, 0.5)
        with self.assertRaises(ValueError):
            estimate_cardinality(100, 1.5)

    def test_join_cost_selection(self):
        self.assertEqual(
            estimate_join_cost(10, 20, "nested_loop"),
            230,
        )
        self.assertEqual(
            estimate_join_cost(10, 20, "hash"),
            30,
        )
        self.assertEqual(
            choose_join_method(10, 20),
            "hash",
        )


if __name__ == "__main__":
    unittest.main()
