
from financial_agent.config import (
    BASE_DIR,
    DATA_DIR,
    REPORT_DIR,
    initialize_directories
)

from financial_agent.pdf_loader import (
    load_all_documents
)


def main():

    initialize_directories()

    print("=" * 60)
    print("APPLE FINANCIAL DOCUMENT ANALYSIS AGENT")
    print("=" * 60)

    print("Project directory:", BASE_DIR)
    print("Data directory:", DATA_DIR)
    print("Report directory:", REPORT_DIR)

    try:

        print("\nLoading financial documents...\n")

        pdf_by_year, pages = load_all_documents()

        print("\nDiscovered PDF files:")

        for year, path in sorted(pdf_by_year.items()):

            print(f"{year}: {path.name}")

        print("\nTotal searchable pages:", len(pages))

        print("\nFirst extracted page:")

        first_page = pages[0]

        print("Year:", first_page["year"])
        print("Page:", first_page["page"])
        print("Source:", first_page["source"])

        print("\nText preview:")

        print(first_page["text"][:500])

        print("\nDocument loading completed successfully!")

        return 0

    except (OSError, ValueError, RuntimeError) as error:

        print("\nApplication error:", error)

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
