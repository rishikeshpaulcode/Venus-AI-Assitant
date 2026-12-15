
import ollama


class EmbeddingEngine:

    def __init__(self, model="nomic-embed-text"):
        self.model = model

    def generate_embedding(self, text: str):
        if not text.strip():
            raise ValueError("Cannot generate an embedding for empty text.")

        response = ollama.embed(
            model=self.model,
            input=text
        )

        return response["embeddings"][0]


if __name__ == "__main__":
    engine = EmbeddingEngine()

    sample_text = """
    Venus is a local personal AI assistant.
    It uses Obsidian as its persistent memory.
    """

    embedding = engine.generate_embedding(sample_text)

    print("Embedding generated successfully.")
    print("Vector dimensions:", len(embedding))
    print("First 10 values:", embedding[:10])
