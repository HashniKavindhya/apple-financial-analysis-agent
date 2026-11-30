
import re
import pymupdf as fitz

from financial_agent.config import CATEGORIES


def parse_current_year_table(year, pdf_path):

    heading = (
        "The following table shows net sales by category"
    )

    with fitz.open(pdf_path) as doc:

        for page_no, page in enumerate(doc, start=1):

            text = page.get_text("text")

            if heading not in text:
                continue

            # Isolate the financial table
            table_text = text.split(heading, 1)[1]

            if "Total net sales" not in table_text:
                continue

            before, after = table_text.split(
                "Total net sales", 1
            )

            table_text = (
                before + "Total net sales" + after[:120]
            )

            lines = [
                line.strip()
                for line in table_text.splitlines()
            ]

            results = {}

            # Extract each financial category
            for category in CATEGORIES:

                for i, line in enumerate(lines):

                    pattern = (
                        re.escape(category)
                        + r" \(\d+\)"
                    )

                    if line == category or re.fullmatch(
                        pattern, line
                    ):

                        for next_line in lines[i+1:i+7]:

                            if re.fullmatch(
                                r"[0-9]{1,3}(?:,[0-9]{3})+",
                                next_line
                            ):

                                results[category] = int(
                                    next_line.replace(",", "")
                                )

                                break

                        break

            validate_financial_data(results, year)

            return {
                "year": year,
                "values": results,
                "source": pdf_path.name,
                "pdf_page": page_no,
                "section":
                    "Item 7 - Products and Services Performance"
            }

    raise ValueError(
        f"Could not find financial table for {year}"
    )


def validate_financial_data(results, year):

    missing = set(CATEGORIES) - set(results)

    if missing:
        raise ValueError(
            f"Missing financial categories in {year}: "
            f"{sorted(missing)}"
        )

    calculated_total = sum(
        results[c] for c in CATEGORIES[:-1]
    )

    reported_total = results["Total net sales"]

    if calculated_total != reported_total:

        raise ValueError(
            f"Financial totals do not match for {year}. "
            f"Calculated: {calculated_total}, "
            f"Reported: {reported_total}"
        )


def load_financial_tables(pdf_by_year):

    return {
        year: parse_current_year_table(year, path)
        for year, path in sorted(pdf_by_year.items())
    }
