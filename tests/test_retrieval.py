
import unittest

import faiss
import numpy as np

from unittest.mock import patch
from financial_agent.retrieval import SemanticRetriever


class TestRetrieval(unittest.TestCase):

    def setUp(self):

        self.retriever = SemanticRetriever()

        self.retriever.chunks = [
            {
                "year": 2023,
                "text": "iPhone revenue"
            },
            {
                "year": 2025,
                "text": "Services revenue"
            }
        ]

        vectors = np.array(
            [[1, 0], [0, 1]],
            dtype=np.float32
        )

        self.retriever.index = faiss.IndexFlatIP(2)

        self.retriever.index.add(vectors)


    def test_search(self):

        with patch.object(
            self.retriever,
            "generate_embeddings",
            return_value=np.array(
                [[1, 0]],
                dtype=np.float32
            )
        ):

            results = self.retriever.search(
                "iPhone",
                k=1
            )

        self.assertEqual(
            results[0]["year"],
            2023
        )


    def test_year_filter(self):

        with patch.object(
            self.retriever,
            "generate_embeddings",
            return_value=np.array(
                [[1, 0]],
                dtype=np.float32
            )
        ):

            results = self.retriever.search(
                "Revenue",
                year=2025
            )

        self.assertEqual(len(results), 1)

        self.assertEqual(
            results[0]["year"],
            2025
        )


    def test_empty_question(self):

        with self.assertRaises(ValueError):

            self.retriever.search("")


    def test_fingerprint(self):

        first = self.retriever.fingerprint(
            [{"text": "Apple"}]
        )

        second = self.retriever.fingerprint(
            [{"text": "Microsoft"}]
        )

        self.assertNotEqual(first, second)


if __name__ == "__main__":

    unittest.main()
