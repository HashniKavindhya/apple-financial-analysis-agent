
from financial_agent.config import CATEGORIES


def calculate_percentage_change(old_value, new_value):

    if old_value == 0:
        raise ValueError(
            "Percentage change is undefined "
            "when the old value is zero"
        )

    return (
        (new_value - old_value)
        / old_value
        * 100
    )


def calculate_revenue_change(
    financial_tables,
    category,
    start_year,
    end_year
):

    if category not in CATEGORIES:
        raise ValueError(
            f"Unsupported category: {category}"
        )

    if start_year not in financial_tables:
        raise ValueError(
            f"Financial data unavailable for {start_year}"
        )

    if end_year not in financial_tables:
        raise ValueError(
            f"Financial data unavailable for {end_year}"
        )

    old = financial_tables[start_year]["values"][category]

    new = financial_tables[end_year]["values"][category]

    return {
        "category": category,
        "start_year": start_year,
        "end_year": end_year,
        "old_millions": old,
        "new_millions": new,
        "absolute_change_millions": new - old,
        "percentage_change":
            calculate_percentage_change(old, new)
    }


def category_ranking(financial_tables, year):

    if year not in financial_tables:
        raise ValueError(
            f"Financial data unavailable for {year}"
        )

    values = financial_tables[year]["values"]

    total = values["Total net sales"]

    if total == 0:
        raise ValueError(
            "Total net sales cannot be zero"
        )

    ranking = []

    for category in CATEGORIES[:-1]:

        revenue = values[category]

        ranking.append({
            "category": category,
            "revenue_millions": revenue,
            "share_percent": revenue / total * 100
        })

    return sorted(
        ranking,
        key=lambda x: x["revenue_millions"],
        reverse=True
    )
