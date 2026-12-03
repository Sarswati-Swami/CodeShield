
import csv
from pathlib import Path

from services.document_extractor import extract_text
from services.text_chunker import chunk_text
from services.embedding_service import EmbeddingService
from services.vector_store import VectorStore


MANIFEST = Path("knowledge_base/document_manifest.csv")


def index_knowledge_base():

    embedding_service = EmbeddingService()
    vector_store = VectorStore()

    with open(
        MANIFEST,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        documents = csv.DictReader(file)

        for item in documents:

            file_path = Path(item["local_path"])

            if not file_path.exists():
                print("File not found:", file_path)
                continue

            print("Processing:", item["title"])

            try:

                # Step 1: Extract text
                text = extract_text(file_path)

                if not text.strip():
                    print("No text found:", file_path)
                    continue

                # Step 2: Chunk text
                chunks = chunk_text(
                    text,
                    chunk_size=800,
                    overlap=100
                )

                # Step 3: Generate embeddings
                embeddings = embedding_service.generate_embeddings(
                    chunks
                )

                # Step 4: Store in ChromaDB
                count = vector_store.store_documents(
                    chunks=chunks,
                    embeddings=embeddings,
                    source=item["source_url"],
                    language=item["category"],
                    category=item["category"],
                    version=item["version"]
                )

                print(f"Indexed {count} chunks successfully.")

            except Exception as error:

                print(
                    f"Failed to process {file_path}: {error}"
                )

    print("Knowledge base indexing completed.")


if __name__ == "__main__":
    index_knowledge_base()
