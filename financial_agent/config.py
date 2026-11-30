
from pathlib import Path


# =====================================
# PROJECT DIRECTORIES
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

REPORT_DIR = BASE_DIR / "reports"


# =====================================
# FINANCIAL SETTINGS
# =====================================

SUPPORTED_YEARS = (2023, 2024, 2025)

CATEGORIES = (
    "iPhone",
    "Mac",
    "iPad",
    "Wearables, Home and Accessories",
    "Services",
    "Total net sales"
)


# =====================================
# TEXT CHUNKING SETTINGS
# =====================================

CHUNK_SIZE = 190

CHUNK_OVERLAP = 35


# =====================================
# EMBEDDING SETTINGS
# =====================================

EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

EMBEDDING_BATCH_SIZE = 64

DEFAULT_TOP_K = 5


# =====================================
# AGENT SETTINGS
# =====================================

AGENT_RECURSION_LIMIT = 20


# =====================================
# REPORT SETTINGS
# =====================================

REPORT_FILENAME = (
    "Apple_Financial_Analysis_Complete_Report.pdf"
)

REPORT_PATH = REPORT_DIR / REPORT_FILENAME


# =====================================
# CREATE REQUIRED DIRECTORIES
# =====================================

def initialize_directories():

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

# VECTOR INDEX SETTINGS

INDEX_DIR = BASE_DIR / "vector_store"

INDEX_PATH = INDEX_DIR / "documents.faiss"

METADATA_PATH = INDEX_DIR / "metadata.json"