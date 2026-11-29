
def citation_for(financial_tables, year):

    table = financial_tables[year]

    return (
        f"{table['source']} "
        f"(PDF page {table['pdf_page']}, "
        f"{table['section']})"
    )


def report_generation_tool(state, financial_tables):

    calc = state["calculation"]

    question = state["question"]

    if "error" in calc:

        return (
            f"Question: {question}\n\n"
            f"Unable to answer: {calc['error']}"
        )

    # Revenue ranking report
    if "ranking" in calc:

        winner = calc["ranking"][0]

        year = calc["year"]

        return (
            f"Question: {question}\n\n"
            f"Finding: {winner['category']} generated "
            f"the highest revenue in {year}.\n"

            f"Revenue: "
            f"${winner['revenue_millions']:,} million.\n"

            f"Revenue share: "
            f"{winner['share_percent']:.2f}%.\n"

            f"Method: Rank categories by revenue.\n"

            f"Source: "
            f"{citation_for(financial_tables, year)}"
        )

    # Revenue comparison report

    start = calc["start_year"]

    end = calc["end_year"]

    change = calc["absolute_change_millions"]

    if change > 0:
        direction = "increased"
    elif change < 0:
        direction = "decreased"
    else:
        direction = "remained unchanged"

    return (
        f"Question: {question}\n\n"

        f"Finding: Apple {calc['category']} "
        f"{direction} between {start} and {end}.\n"

        f"{start} revenue: "
        f"${calc['old_millions']:,} million.\n"

        f"{end} revenue: "
        f"${calc['new_millions']:,} million.\n"

        f"Absolute change: "
        f"{change:+,} USD million.\n"

        f"Percentage change: "
        f"{calc['percentage_change']:+.2f}%.\n"

        f"Method: (new - old) / old x 100.\n"

        f"Sources:\n"
        f"{citation_for(financial_tables, start)}\n"
        f"{citation_for(financial_tables, end)}"
    )
