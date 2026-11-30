
import unittest

from financial_agent.calculations import (
    calculate_percentage_change,
    calculate_revenue_change
)

from financial_agent.classifier import (
    classify_question,
    extract_years,
    extract_category
)

from financial_agent.financial_parser import (
    validate_financial_data
)


class TestFinancialTools(unittest.TestCase):

    def test_percentage_change(self):

        self.assertAlmostEqual(
            calculate_percentage_change(100, 120),
            20
        )


    def test_zero_division(self):

        with self.assertRaises(ValueError):
            calculate_percentage_change(0, 100)


    def test_revenue_change(self):

        tables = {
            2023: {
                "values": {
                    "Total net sales": 383285
                }
            },
            2025: {
                "values": {
                    "Total net sales": 416161
                }
            }
        }

        result = calculate_revenue_change(
            tables,
            "Total net sales",
            2023,
            2025
        )

        self.assertEqual(
            result["absolute_change_millions"],
            32876
        )


    def test_classifier(self):

        self.assertEqual(
            classify_question(
                "Compare iPhone revenue"
            ),
            "category_revenue_change"
        )


    def test_category(self):

        self.assertEqual(
            extract_category("Compare Mac revenue"),
            "Mac"
        )


    def test_years(self):

        self.assertEqual(
            extract_years("Compare 2025 and 2023"),
            [2023, 2025]
        )


    def test_unsupported_year(self):

        with self.assertRaises(ValueError):
            extract_years("Compare 2023 and 2026")


    def test_missing_financial_data(self):

        with self.assertRaises(ValueError):

            validate_financial_data(
                {"iPhone": 200000},
                2025
            )


if __name__ == "__main__":
    unittest.main()
