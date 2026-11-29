
import unittest

from unittest.mock import Mock

from financial_agent.workflow import (
    build_agent,
    run_agent
)


class TestWorkflow(unittest.TestCase):

    def setUp(self):

        retriever = Mock()

        retriever.search.return_value = []

        financial_tables = {
            2023: {
                "year": 2023,
                "values": {
                    "Total net sales": 383285
                },
                "source": "Test_Apple_2023.pdf",
                "pdf_page": 1,
                "section": "Test Financial Section"
            },

            2025: {
                "year": 2025,
                "values": {
                    "Total net sales": 416161
                },
                "source": "Test_Apple_2025.pdf",
                "pdf_page": 1,
                "section": "Test Financial Section"
            }
        }

        self.agent = build_agent(
            retriever,
            financial_tables
        )


    def test_revenue_change(self):

        result = run_agent(
            self.agent,
            "Compare revenue between 2023 and 2025"
        )

        self.assertEqual(
            result["calculation"][
                "absolute_change_millions"
            ],
            32876
        )


    def test_completed_steps(self):

        result = run_agent(
            self.agent,
            "Compare revenue between 2023 and 2025"
        )

        self.assertEqual(
            result["steps_done"],
            [
                "RETRIEVE",
                "CALCULATE",
                "REPORT"
            ]
        )


    def test_unsupported_year(self):

        result = run_agent(
            self.agent,
            "Compare revenue between 2023 and 2026"
        )

        self.assertIn(
            "error",
            result["calculation"]
        )


    def test_unsupported_question(self):

        result = run_agent(
            self.agent,
            "What is Apple's share price?"
        )

        self.assertIn(
            "error",
            result["calculation"]
        )


    def test_empty_question(self):

        with self.assertRaises(ValueError):

            run_agent(self.agent, "")


if __name__ == "__main__":

    unittest.main()
