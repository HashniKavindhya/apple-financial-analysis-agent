
import io
import matplotlib

# Use a non-interactive backend for PDF generation
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from financial_agent.calculations import (
    category_ranking
)


def figure_to_buffer(fig):

    buffer = io.BytesIO()

    fig.savefig(
        buffer,
        format="png",
        dpi=150,
        bbox_inches="tight"
    )

    buffer.seek(0)

    plt.close(fig)

    return buffer


def create_revenue_chart(financial_tables):

    years = sorted(financial_tables)

    revenues = [
        financial_tables[y]["values"]["Total net sales"]
        / 1000
        for y in years
    ]

    fig, ax = plt.subplots(
        figsize=(8, 4)
    )

    bars = ax.bar(
        [str(y) for y in years],
        revenues,
        color="#2563eb"
    )

    ax.set_title("Apple Total Net Sales")

    ax.set_xlabel("Fiscal Year")
    ax.set_ylabel("USD Billions")

    ax.set_ylim(0, max(revenues) * 1.2)

    ax.bar_label(
        bars,
        labels=[
            f"${v:.1f}B"
            for v in revenues
        ],
        padding=5
    )

    fig.tight_layout()

    return figure_to_buffer(fig)


def create_category_chart(financial_tables, year):

    ranking = category_ranking(
        financial_tables,
        year
    )

    names = [
        r["category"]
        for r in reversed(ranking)
    ]

    values = [
        r["revenue_millions"] / 1000
        for r in reversed(ranking)
    ]

    fig, ax = plt.subplots(
        figsize=(8, 4)
    )

    bars = ax.barh(
        names,
        values,
        color="#0f766e"
    )

    ax.set_title(
        f"Revenue by Category - {year}"
    )

    ax.set_xlabel("USD Billions")

    ax.set_xlim(0, max(values) * 1.25)

    ax.bar_label(
        bars,
        labels=[
            f"${v:.1f}B"
            for v in values
        ],
        padding=4
    )

    fig.tight_layout()

    return figure_to_buffer(fig)


def create_all_charts(financial_tables):

    latest_year = max(financial_tables)

    return {
        "revenue": create_revenue_chart(
            financial_tables
        ),

        "categories": create_category_chart(
            financial_tables,
            latest_year
        )
    }
