
from financial_agent.classifier import (
    classify_question,
    extract_years,
    extract_category
)

from financial_agent.calculations import (
    calculate_revenue_change,
    category_ranking
)


class AgentNodes:

    def __init__(self, retriever, financial_tables):

        self.retriever = retriever
        self.financial_tables = financial_tables


    # ==================================
    # 1. RETRIEVAL NODE
    # ==================================

    def retrieve_node(self, state):

        question = state["question"]

        task = classify_question(question)
        category = extract_category(question)

        try:

            years = extract_years(question)

        except ValueError as error:

            return {
                "task_type": task,
                "calculation": {
                    "error": str(error)
                },
                "evidence": [],
                "steps_done":
                    state.get("steps_done", [])
                    + ["RETRIEVE"]
            }

        evidence = self.retriever.search(
            question,
            k=4,
            year=years[0] if len(years) == 1 else None
        )

        return {
            "task_type": task,
            "category": category,
            "years": years,
            "evidence": evidence,
            "financial_data": self.financial_tables,
            "steps_done":
                state.get("steps_done", [])
                + ["RETRIEVE"]
        }


    # ==================================
    # 2. CALCULATION NODE
    # ==================================

    def calculate_node(self, state):

        task = state["task_type"]
        years = state.get("years", [])

        try:

            if "error" in state.get("calculation", {}):

                calculation = state["calculation"]

            elif task == "largest_category":

                if len(years) > 1:
                    raise ValueError(
                        "Specify only one year for ranking"
                    )

                year = (
                    years[0]
                    if years
                    else max(self.financial_tables)
                )

                calculation = {
                    "year": year,
                    "ranking": category_ranking(
                        self.financial_tables,
                        year
                    )
                }

            elif task in (
                "total_revenue_change",
                "services_growth",
                "category_revenue_change"
            ):

                if len(years) != 2:
                    raise ValueError(
                        "Please specify two financial years"
                    )

                calculation = calculate_revenue_change(
                    self.financial_tables,
                    state["category"],
                    years[0],
                    years[1]
                )

            else:

                calculation = {
                    "error": "Question not supported"
                }

        except (ValueError, KeyError) as error:

            calculation = {
                "error": str(error)
            }

        return {
            "calculation": calculation,
            "steps_done":
                state["steps_done"] + ["CALCULATE"]
        }


    # ==================================
    # 3. TEMPORARY REPORT NODE
    # ==================================

    def report_node(self, state):

        calculation = state["calculation"]

        if "error" in calculation:

            report = (
                "Unable to answer: "
                + calculation["error"]
            )

        elif "ranking" in calculation:

            winner = calculation["ranking"][0]

            report = (
                f"In {calculation['year']}, "
                f"{winner['category']} generated "
                f"the highest revenue of "
                f"${winner['revenue_millions']:,} million, "
                f"representing "
                f"{winner['share_percent']:.2f}% "
                f"of total revenue."
            )

        else:

            report = (
                f"Apple {calculation['category']} "
                f"changed from "
                f"${calculation['old_millions']:,} million "
                f"in {calculation['start_year']} "
                f"to "
                f"${calculation['new_millions']:,} million "
                f"in {calculation['end_year']}.\n"
                f"Absolute change: "
                f"${calculation['absolute_change_millions']:+,} "
                f"million.\n"
                f"Percentage change: "
                f"{calculation['percentage_change']:+.2f}%."
            )

        return {
            "report": report,
            "steps_done":
                state["steps_done"] + ["REPORT"]
        }
