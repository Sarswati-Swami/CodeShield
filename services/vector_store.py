
import chromadb
import hashlib


class VectorStore:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path="./vector_store"
        )

        self.collection = self.client.get_or_create_collection(
            name="secure_coding",
            metadata={"hnsw:space": "cosine"}
        )

    def generate_chunk_id(self, source, version, chunk_number):

        unique_string = (
            f"{source}|{version}|{chunk_number}"
        )

        return hashlib.sha256(
            unique_string.encode("utf-8")
        ).hexdigest()

    def store_documents(
        self,
        chunks,
        embeddings,
        source,
        language,
        category,
        version
    ):

        ids = []
        metadatas = []

        for i, chunk in enumerate(chunks):

            chunk_id = self.generate_chunk_id(
                source,
                version,
                i
            )

            ids.append(chunk_id)

            metadatas.append({
                "source": source,
                "language": language,
                "category": category,
                "version": version,
                "chunk_number": i
            })

        if chunks:

            self.collection.upsert(
                ids=ids,
                documents=chunks,
                embeddings=embeddings.tolist(),
                metadatas=metadatas
            )

        return len(chunks)
