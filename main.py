
from financial_agent.config import (
    initialize_directories
)

from financial_agent.pdf_loader import (
    load_all_documents
)

from financial_agent.chunking import (
    create_document_chunks
)

from financial_agent.retrieval import (
    SemanticRetriever
)

from financial_agent.financial_parser import (
    load_financial_tables
)

from financial_agent.workflow import (
    build_agent,
    run_agent
)


def main():

    try:

        initialize_directories()

        print("=" * 60)
        print("APPLE FINANCIAL DOCUMENT ANALYSIS AGENT")
        print("=" * 60)

        # 1. Load documents

        pdf_by_year, pages = load_all_documents()

        # 2. Create text chunks

        chunks = create_document_chunks(pages)

        print("Total chunks:", len(chunks))

        # 3. Extract financial tables

        financial_tables = load_financial_tables(
            pdf_by_year
        )

        # 4. Prepare semantic retrieval

        retriever = SemanticRetriever()

        retriever.prepare(chunks)

        # 5. Build LangGraph agent

        agent = build_agent(
            retriever,
            financial_tables
        )

        print("\nAgent initialized successfully!")

        print("Type 'exit' to close the application.")

        # 6. Accept multiple questions

        while True:

            question = input(
                "\nEnter your financial question: "
            )

            if question.strip().lower() == "exit":
                break

            if not question.strip():
                continue

            # Execute the complete agent

            result = run_agent(
                agent,
                question
            )

            # Display report

            print("\n" + "=" * 60)

            print(result["report"])

            print("\nCompleted steps:")

            print(result["steps_done"])

            # Display supporting evidence

            print("\nSupporting evidence:")

            for hit in result.get("evidence", []):

                print(
                    f"\n{hit['source']} "
                    f"| Page {hit['page']} "
                    f"| Score: {hit['score']:.4f}"
                )

                print(hit["text"][:200])

        print("\nApplication closed.")

        return 0

    except (
        OSError,
        ValueError,
        RuntimeError,
        TypeError
    ) as error:

        print("\nApplication error:", error)

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
