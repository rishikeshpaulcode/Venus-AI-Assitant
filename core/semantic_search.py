
from embedding import EmbeddingEngine
from vector_store import VectorStore


class SemanticSearch:

    def __init__(self, max_distance=0.7):
        self.embedding_engine = EmbeddingEngine()
        self.vector_store = VectorStore()
        self.max_distance = max_distance

    def search(
        self,
        query: str,
        n_results: int = 5,
        max_distance=None
    ):

        if not query.strip():
            return []

        query_embedding = self.embedding_engine.generate_embedding(query)

        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=n_results
        )

        threshold = (
            self.max_distance
            if max_distance is None
            else max_distance
        )

        matches = []

        for i in range(len(results["ids"][0])):

            distance = results["distances"][0][i]

            # Discard results that are insufficiently relevant.
            if threshold is not None and distance > threshold:
                continue

            metadata = results["metadatas"][0][i]

            matches.append({
                "source": metadata["source"],
                "chunk": results["documents"][0][i],
                "distance": distance,
                "chunk_index": metadata.get("chunk_index")
            })

        return matches


if __name__ == "__main__":

    search_engine = SemanticSearch()

    print("Venus Semantic Search")
    print("---------------------")

    while True:

        query = input("\nSearch: ").strip()

        if query.lower() in ("exit", "quit"):
            break

        try:
            results = search_engine.search(query)

            if not results:
                print("No sufficiently relevant results found.")
                continue

            for index, result in enumerate(results, start=1):

                print(f"\nResult {index}")
                print(f"Source: {result['source']}")
                print(f"Chunk: {result['chunk_index']}")
                print(f"Distance: {result['distance']:.4f}")
                print(f"Content:\n{result['chunk']}")

        except Exception as error:
            print(f"Search error: {error}")
