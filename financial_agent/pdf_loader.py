
import re
import pymupdf as fitz
from pathlib import Path


from financial_agent.config import (
    DATA_DIR,
    SUPPORTED_YEARS
)


# =====================================
# 1. DETECT FINANCIAL YEAR
# =====================================

def detect_year(filename):

    match = re.search(
        r"\b20(?:23|24|25)\b",
        filename.replace("_", " ")
    )

    if match:
        return int(match.group(0))

    return None


# =====================================
# 2. DISCOVER PDF FILES
# =====================================

def discover_pdf_files(data_dir=DATA_DIR):

    data_dir = Path(data_dir)

    if not data_dir.is_dir():
        raise FileNotFoundError(
            f"Data directory not found: {data_dir}"
        )

    pdf_by_year = {}

    for pdf_path in sorted(data_dir.iterdir()):

        if not pdf_path.is_file():
            continue

        if pdf_path.suffix.lower() != ".pdf":
            continue

        year = detect_year(pdf_path.name)

        if year is None:
            continue

        if year in pdf_by_year:
            raise ValueError(
                f"Multiple PDF files found for {year}"
            )

        pdf_by_year[year] = pdf_path

    return pdf_by_year


# =====================================
# 3. VALIDATE PDF FILES
# =====================================

def validate_pdf_files(pdf_by_year):

    expected_years = set(SUPPORTED_YEARS)

    detected_years = set(pdf_by_year)

    missing_years = expected_years - detected_years

    if missing_years:
        raise ValueError(
            f"Missing financial reports for years: "
            f"{sorted(missing_years)}"
        )

    for year, pdf_path in pdf_by_year.items():

        if not pdf_path.is_file():
            raise FileNotFoundError(
                f"PDF file for {year} not found: "
                f"{pdf_path}"
            )

        if pdf_path.stat().st_size == 0:
            raise ValueError(
                f"PDF file for {year} is empty"
            )


# =====================================
# 4. EXTRACT PDF PAGES
# =====================================

def extract_pdf_pages(year, pdf_path):

    pages = []

    try:

        with fitz.open(pdf_path) as document:

            if not document.is_pdf:
                raise ValueError(
                    f"Invalid PDF document: {pdf_path.name}"
                )

            if document.needs_pass:
                raise ValueError(
                    f"Password-protected PDF: {pdf_path.name}"
                )

            for page_num, page in enumerate(document, 1):

                content = page.get_text("text")

                if not content.strip():
                    continue

                pages.append({
                    "year": year,
                    "page": page_num,
                    "source": pdf_path.name,
                    "text": content
                })

    except (fitz.FileDataError, OSError) as error:

        raise RuntimeError(
            f"Failed to read PDF: {pdf_path.name}"
        ) from error

    if not pages:
        raise ValueError(
            f"No searchable text found in {pdf_path.name}"
        )

    return pages


# =====================================
# 5. LOAD ALL DOCUMENTS
# =====================================

def load_all_documents(data_dir=DATA_DIR):

    pdf_by_year = discover_pdf_files(data_dir)

    validate_pdf_files(pdf_by_year)

    all_pages = []

    for year, pdf_path in sorted(pdf_by_year.items()):

        pages = extract_pdf_pages(year, pdf_path)

        all_pages.extend(pages)

        print(
            f"{year}: processed {len(pages)} pages"
        )

    return pdf_by_year, all_pages
