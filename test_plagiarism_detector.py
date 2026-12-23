import unittest

from plagiarism_detector import compare_two


class CompareTwoTests(unittest.TestCase):
    def test_identifier_renames_do_not_change_scores(self):
        source_a = (
            "def two_sum(nums, target):\n"
            "    seen = {}\n"
            "    for i, value in enumerate(nums):\n"
            "        if target - value in seen:\n"
            "            return [seen[target - value], i]\n"
            "        seen[value] = i\n"
        )
        source_b = (
            "def find_pair(items, goal):\n"
            "    lookup = {}\n"
            "    for position, number in enumerate(items):\n"
            "        if goal - number in lookup:\n"
            "            return [lookup[goal - number], position]\n"
            "        lookup[number] = position\n"
        )

        result = compare_two(source_a, source_b)

        self.assertEqual(result["token"], 1.0)
        self.assertEqual(result["ast"], 1.0)
        self.assertEqual(result["final"], 1.0)
        self.assertTrue(result["verdict"].startswith("HIGH"))

    def test_different_program_structures_score_lower(self):
        result = compare_two(
            "def calculate(value):\n    return value + 1\n",
            "class Marker:\n    pass\n",
        )

        self.assertLess(result["final"], 0.5)
        self.assertTrue(result["verdict"].startswith("LOW"))

    def test_syntax_errors_have_zero_structure_score(self):
        result = compare_two("def (", "def (")

        self.assertEqual(result["ast"], 0.0)
        self.assertEqual(result["token"], 1.0)
        self.assertEqual(result["final"], 0.4)

    def test_empty_or_comment_only_inputs_do_not_match_as_programs(self):
        result = compare_two("# nothing to compare\n", "# still nothing\n")

        self.assertEqual(result["token"], 0.0)
        self.assertEqual(result["ast"], 0.0)
        self.assertEqual(result["final"], 0.0)


if __name__ == "__main__":
    unittest.main()
