
import json
import hashlib
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

from financial_agent.config import (
    EMBEDDING_MODEL,
    EMBEDDING_BATCH_SIZE,
    DEFAULT_TOP_K,
    INDEX_DIR,
    INDEX_PATH,
    METADATA_PATH
)


class SemanticRetriever:

    # 1. Initialize the retriever
    def __init__(self):

        self.model = None
        self.index = None
        self.chunks = []


    # 2. Load the embedding model
    def load_model(self):

        if self.model is None:

            print("Loading embedding model...")

            self.model = SentenceTransformer(
                EMBEDDING_MODEL
            )

        return self.model


    # 3. Generate embeddings
    def generate_embeddings(self, texts):

        model = self.load_model()

        vectors = model.encode(
            texts,
            batch_size=EMBEDDING_BATCH_SIZE,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=len(texts) > 1
        )

        return np.asarray(
            vectors,
            dtype=np.float32
        )


    # 4. Create a document fingerprint
    def fingerprint(self, chunks):

        content = json.dumps(
            {
                "model": EMBEDDING_MODEL,
                "chunks": chunks
            },
            sort_keys=True,
            ensure_ascii=False
        )

        return hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()


    # 5. Build the FAISS index
    def build_index(self, chunks):

        if not chunks:
            raise ValueError(
                "No document chunks available"
            )

        self.chunks = chunks

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        vectors = self.generate_embeddings(texts)

        dimension = vectors.shape[1]

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(vectors)

        print("Embedding dimension:", dimension)
        print("Indexed vectors:", self.index.ntotal)


    # 6. Search for relevant text
    def search(
        self,
        question,
        k=DEFAULT_TOP_K,
        year=None
    ):

        if self.index is None:
            raise RuntimeError(
                "Vector index is not initialized"
            )

        if not isinstance(question, str):
            raise TypeError(
                "Question must be a string"
            )

        if not question.strip():
            raise ValueError(
                "Question cannot be empty"
            )

        if type(k) is not int or k <= 0:
            raise ValueError(
                "k must be a positive integer"
            )

        query_vector = self.generate_embeddings(
            [question]
        )

        search_count = (
            len(self.chunks)
            if year is not None
            else min(k, len(self.chunks))
        )

        scores, ids = self.index.search(
            query_vector,
            search_count
        )

        results = []

        for score, idx in zip(
            scores[0],
            ids[0]
        ):

            if idx < 0:
                continue

            chunk = self.chunks[idx]

            if year is not None:

                if chunk["year"] != year:
                    continue

            results.append({
                **chunk,
                "score": float(score)
            })

            if len(results) == k:
                break

        return results


    # 7. Save index and metadata
    def save_index(self):

        if self.index is None:
            raise RuntimeError(
                "No index to save"
            )

        INDEX_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            self.index,
            str(INDEX_PATH)
        )

        metadata = {
            "fingerprint": self.fingerprint(self.chunks),
            "model": EMBEDDING_MODEL,
            "chunks": self.chunks
        }

        with open(
            METADATA_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                metadata,
                file,
                ensure_ascii=False
            )

        print("Vector index saved successfully.")


    # 8. Load an existing index
    def load_index(self, chunks):

        if not INDEX_PATH.exists():
            return False

        if not METADATA_PATH.exists():
            return False

        try:

            with open(
                METADATA_PATH,
                "r",
                encoding="utf-8"
            ) as file:

                metadata = json.load(file)

            if metadata["fingerprint"] != self.fingerprint(chunks):

                print("Document changes detected.")
                return False

            if metadata["chunks"] != chunks:
                return False

            if metadata["model"] != EMBEDDING_MODEL:
                return False

            index = faiss.read_index(
                str(INDEX_PATH)
            )

            if index.ntotal != len(chunks):
                return False

            self.index = index
            self.chunks = metadata["chunks"]

            print("Existing vector index loaded.")

            return True

        except (
            OSError,
            ValueError,
            KeyError,
            RuntimeError
        ):

            return False


    # 9. Load or build the index
    def prepare(self, chunks):

        if not chunks:
            raise ValueError(
                "No document chunks available"
            )

        if self.load_index(chunks):

            return

        print("Building a new vector index...")

        self.build_index(chunks)

        self.save_index()
