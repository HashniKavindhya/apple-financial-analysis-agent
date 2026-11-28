
from financial_agent.config import (
    BASE_DIR,
    DATA_DIR,
    REPORT_DIR,
    SUPPORTED_YEARS,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    EMBEDDING_MODEL,
    initialize_directories
)


def main():

    # Create application directories
    initialize_directories()

    print("=" * 60)
    print("APPLE FINANCIAL DOCUMENT ANALYSIS AGENT")
    print("=" * 60)

    print("Project directory:", BASE_DIR)

    print("Data directory:", DATA_DIR)

    print("Report directory:", REPORT_DIR)

    print("Supported years:", SUPPORTED_YEARS)

    print("Chunk size:", CHUNK_SIZE)

    print("Chunk overlap:", CHUNK_OVERLAP)

    print("Embedding model:", EMBEDDING_MODEL)

    print("\nApplication initialized successfully!")


if __name__ == "__main__":

    main()
