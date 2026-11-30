
import re

from financial_agent.config import (
    CATEGORIES,
    SUPPORTED_YEARS
)


def classify_question(question):

    q = question.lower()

    if (
        any(w in q for w in ("which", "what"))
        and any(
            w in q
            for w in ("most", "highest", "largest")
        )
        and any(
            w in q
            for w in ("category", "product")
        )
    ):
        return "largest_category"

    growth_words = (
        "change",
        "grow",
        "growth",
        "increase",
        "decrease",
        "compare",
        "decline"
    )

    has_growth = any(
        w in q for w in growth_words
    )

    if "services" in q and has_growth:

        return "services_growth"

    if has_growth:

        for category in CATEGORIES[:-1]:

            if re.search(
                r"\b" + re.escape(category.lower()) + r"\b",
                q
            ):

                return "category_revenue_change"

    if (
        any(
            w in q
            for w in ("revenue", "net sales", "sales")
        )
        and has_growth
    ):

        return "total_revenue_change"

    return "unsupported"


def extract_years(question):

    years = [
        int(y)
        for y in re.findall(
            r"\b(?:19|20)\d{2}\b",
            question
        )
    ]

    unsupported = set(years) - set(SUPPORTED_YEARS)

    if unsupported:

        raise ValueError(
            f"Unsupported financial years: "
            f"{sorted(unsupported)}"
        )

    return sorted(set(years))


def extract_category(question):

    q = question.lower()

    for category in CATEGORIES[:-1]:

        if re.search(
            r"\b" + re.escape(category.lower()) + r"\b",
            q
        ):

            return category

    return "Total net sales"
