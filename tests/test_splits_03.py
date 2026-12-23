import unittest

from hydroguard.splits import split_by_scenario


class ScenarioSplitTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"scenario_id": scenario, "reading": index}
            for scenario in ("A", "B", "C", "D", "E", "F")
            for index in range(2)
        ]

    def test_scenarios_are_disjoint_and_all_rows_are_kept(self):
        result = split_by_scenario(self.rows, seed=5)
        scenario_sets = [set(values) for values in result["scenario_ids"].values()]
        self.assertEqual(sum(map(len, scenario_sets)), len(set.union(*scenario_sets)))
        self.assertEqual(result["row_count"], len(self.rows))
        self.assertEqual(sum(map(len, result["splits"].values())), len(self.rows))

    def test_assignment_is_reproducible(self):
        first = split_by_scenario(self.rows, seed=11)
        second = split_by_scenario(self.rows, seed=11)
        self.assertEqual(first["scenario_ids"], second["scenario_ids"])

    def test_rejects_too_few_scenarios(self):
        with self.assertRaisesRegex(ValueError, "quality gate failed"):
            split_by_scenario(self.rows[:4], min_scenarios=3)

    def test_rejects_rows_without_scenario_id(self):
        with self.assertRaisesRegex(ValueError, "scenario_id"):
            split_by_scenario([{"reading": 1}])


if __name__ == "__main__":
    unittest.main()
