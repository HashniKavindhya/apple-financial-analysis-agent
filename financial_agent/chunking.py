
from financial_agent.config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


# =====================================
# 1. VALIDATE CHUNK SETTINGS
# =====================================

def validate_chunk_settings(size, overlap):

    if type(size) is not int:
        raise TypeError(
            "Chunk size must be an integer"
        )

    if type(overlap) is not int:
        raise TypeError(
            "Chunk overlap must be an integer"
        )

    if size <= 0:
        raise ValueError(
            "Chunk size must be greater than zero"
        )

    if overlap < 0:
        raise ValueError(
            "Chunk overlap cannot be negative"
        )

    if overlap >= size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size"
        )


# =====================================
# 2. SPLIT TEXT INTO CHUNKS
# =====================================

def split_into_chunks(
    text,
    size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    validate_chunk_settings(size, overlap)

    if not isinstance(text, str):
        raise TypeError("Text must be a string")

    words = text.split()

    if not words:
        return []

    chunks = []

    step = size - overlap

    for start in range(0, len(words), step):

        end = start + size

        piece = " ".join(words[start:end])

        chunks.append(piece)

        # Stop when all words have been covered
        if end >= len(words):
            break

    return chunks


# =====================================
# 3. GENERATE UNIQUE CHUNK ID
# =====================================

def generate_chunk_id(
    year,
    page,
    chunk_number
):

    return (
        f"{year}_"
        f"p{page:04d}_"
        f"c{chunk_number:03d}"
    )


# =====================================
# 4. CREATE DOCUMENT CHUNKS
# =====================================

def create_document_chunks(
    pages,
    size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    validate_chunk_settings(size, overlap)

    all_chunks = []

    required_fields = {
        "year",
        "page",
        "source",
        "text"
    }

    for page in pages:

        # Validate the page record
        if not isinstance(page, dict):
            raise TypeError(
                "Each page must be a dictionary"
            )

        missing_fields = required_fields - set(page)

        if missing_fields:
            raise ValueError(
                f"Missing page metadata: "
                f"{sorted(missing_fields)}"
            )

        # Split the page text
        pieces = split_into_chunks(
            page["text"],
            size,
            overlap
        )

        # Create individual chunk records
        for chunk_number, piece in enumerate(
            pieces, start=1
        ):

            chunk_id = generate_chunk_id(
                page["year"],
                page["page"],
                chunk_number
            )

            all_chunks.append({
                "chunk_id": chunk_id,
                "year": page["year"],
                "page": page["page"],
                "source": page["source"],
                "chunk_number": chunk_number,
                "word_count": len(piece.split()),
                "text": piece
            })

    return all_chunks
