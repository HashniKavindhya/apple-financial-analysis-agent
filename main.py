from financial_agent.retrieval import SemanticRetriever
from financial_agent.config import (
    BASE_DIR,
    DATA_DIR,
    REPORT_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    initialize_directories
)

from financial_agent.pdf_loader import (
    load_all_documents
)

from financial_agent.chunking import (
    create_document_chunks
)

from financial_agent.financial_parser import (
    load_financial_tables
)

from financial_agent.calculations import (
    calculate_revenue_change,
    category_ranking
)

from financial_agent.classifier import (
    classify_question,
    extract_years,
    extract_category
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

        # =================================
        # 1. LOAD PDF DOCUMENTS
        # =================================

        print("\nLoading financial documents...\n")

        pdf_by_year, pages = load_all_documents()

        print("\nExtracting financial tables...")

        financial_tables = load_financial_tables(pdf_by_year)

        for year, table in financial_tables.items():

            print(
                year,
                "Total revenue:",
                table["values"]["Total net sales"]
            )

        print("\nDiscovered PDF files:")

        for year, path in sorted(pdf_by_year.items()):
            print(f"{year}: {path.name}")

        print("\nTotal searchable pages:", len(pages))


        # =================================
        # 2. CREATE TEXT CHUNKS
        # =================================

        print("\nCreating text chunks...")

        print("Chunk size:", CHUNK_SIZE)
        print("Chunk overlap:", CHUNK_OVERLAP)

        chunks = create_document_chunks(pages)

        if not chunks:
            raise ValueError(
                "No text chunks were generated"
            )

        print("Total chunks:", len(chunks))


        # =================================
        # 3. PREVIEW FIRST CHUNK
        # =================================

        first_chunk = chunks[0]

        print("\nFirst chunk details:")

        print("ID:", first_chunk["chunk_id"])
        print("Year:", first_chunk["year"])
        print("Page:", first_chunk["page"])
        print("Source:", first_chunk["source"])
        print("Word count:", first_chunk["word_count"])

        print("\nText preview:")

        print(first_chunk["text"][:500])


        # =================================
        # 4. DISPLAY CHUNKS BY YEAR
        # =================================

        print("\nChunks by financial year:")

        for year in sorted(pdf_by_year):

            count = sum(
                1 for chunk in chunks
                if chunk["year"] == year
            )

            print(f"{year}: {count} chunks")

        print("\nText chunking completed successfully!")

        # =================================
        # 3. SEMANTIC RETRIEVAL
        # =================================

        print("\nPreparing semantic retrieval...")

        retriever = SemanticRetriever()

        retriever.prepare(chunks)

        question = input("\nEnter your question: ")

        task = classify_question(question)

        years = extract_years(question)

        category = extract_category(question)

        print("\nTask:", task)
        print("Category:", category)
        print("Years:", years)

        results = retriever.search(
            question,
            k=3
        )

        print("\nSearch results:")

        for i, hit in enumerate(results, 1):

            print(f"\nResult {i}")

            print("Chunk ID:", hit["chunk_id"])
            print("Year:", hit["year"])
            print("Page:", hit["page"])
            print("Source:", hit["source"])
            print("Similarity:", round(hit["score"], 4))

            print("Text:", hit["text"][:400])

        print("\nFinancial calculation:")

        if task == "largest_category":

            if len(years) > 1:
                raise ValueError(
                    "Please specify only one year for ranking"
                )

            year = years[0] if years else max(financial_tables)

            ranking = category_ranking(
                financial_tables,
                year
            )

            for item in ranking:
                print(item)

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
                financial_tables,
                category,
                years[0],
                years[1]
            )

            print(calculation)

        else:

            print("Question not currently supported.")
        

                

        return 0

    except (OSError, ValueError, RuntimeError, TypeError) as error:

        print("\nApplication error:", error)

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
