
import unittest

from financial_agent.chunking import (
    validate_chunk_settings,
    split_into_chunks,
    generate_chunk_id,
    create_document_chunks
)


class TestChunking(unittest.TestCase):

    # Test 1: Normal overlapping chunks
    def test_overlapping_chunks(self):

        text = "one two three four five six seven eight"

        result = split_into_chunks(
            text,
            size=5,
            overlap=2
        )

        expected = [
            "one two three four five",
            "four five six seven eight"
        ]

        self.assertEqual(result, expected)


    # Test 2: Empty text
    def test_empty_text(self):

        result = split_into_chunks("")

        self.assertEqual(result, [])


    # Test 3: Short text
    def test_short_text(self):

        result = split_into_chunks(
            "Apple revenue",
            size=190,
            overlap=35
        )

        self.assertEqual(
            result,
            ["Apple revenue"]
        )


    # Test 4: Invalid chunk size
    def test_invalid_size(self):

        with self.assertRaises(ValueError):

            validate_chunk_settings(
                size=0,
                overlap=0
            )


    # Test 5: Invalid overlap
    def test_invalid_overlap(self):

        with self.assertRaises(ValueError):

            validate_chunk_settings(
                size=5,
                overlap=5
            )


    # Test 6: Invalid data type
    def test_invalid_text_type(self):

        with self.assertRaises(TypeError):

            split_into_chunks(12345)


    # Test 7: Chunk ID format
    def test_chunk_id(self):

        result = generate_chunk_id(
            2025,
            12,
            1
        )

        self.assertEqual(
            result,
            "2025_p0012_c001"
        )


    # Test 8: Metadata preservation
    def test_metadata_preservation(self):

        pages = [
            {
                "year": 2025,
                "page": 12,
                "source": "Apple_2025.pdf",
                "text": "one two three four five six"
            }
        ]

        chunks = create_document_chunks(
            pages,
            size=4,
            overlap=2
        )

        self.assertEqual(len(chunks), 2)

        self.assertEqual(
            chunks[0]["year"], 2025
        )

        self.assertEqual(
            chunks[0]["page"], 12
        )

        self.assertEqual(
            chunks[0]["source"],
            "Apple_2025.pdf"
        )

        self.assertEqual(
            chunks[0]["word_count"], 4
        )

        self.assertNotEqual(
            chunks[0]["chunk_id"],
            chunks[1]["chunk_id"]
        )


    # Test 9: Missing metadata
    def test_missing_metadata(self):

        pages = [
            {
                "year": 2025,
                "text": "Financial information"
            }
        ]

        with self.assertRaises(ValueError):

            create_document_chunks(pages)


if __name__ == "__main__":

    unittest.main()
