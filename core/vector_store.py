
import chromadb


class VectorStore:

    def __init__(self, path="./chroma_db"):
        self.client = chromadb.PersistentClient(path=path)

        self.collection = self.client.get_or_create_collection(
            name="obsidian_memory",
            metadata={"hnsw:space": "cosine"}
        )

    def reset_collection(self):
        self.client.delete_collection("obsidian_memory")

        self.collection = self.client.create_collection(
            name="obsidian_memory",
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, ids, documents, embeddings, metadatas):
        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def search(self, query_embedding, n_results=5):
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )

    def get_note_metadata(self, source):
        result = self.collection.get(
            where={"source": source},
            include=["metadatas"],
            limit=1
        )

        if result["metadatas"]:
            return result["metadatas"][0]

        return None

    def delete_by_source(self, source):
        self.collection.delete(
            where={"source": source}
        )

    def get_all_sources(self):
        result = self.collection.get(
            include=["metadatas"]
        )

        return {
            metadata["source"]
            for metadata in result["metadatas"]
            if metadata and "source" in metadata
        }

    def count(self):
        return self.collection.count()


if __name__ == "__main__":
    store = VectorStore()

    print("ChromaDB initialized successfully.")
    print("Collection:", store.collection.name)
    print("Stored documents:", store.count())
