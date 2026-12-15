
import re
from collections import defaultdict

from main import ObsidianMemory


class MemoryRetriever:

    STOPWORDS = {
        "what", "is", "are", "was", "were", "the",
        "a", "an", "my", "your", "our", "their",
        "and", "or", "but", "to", "of", "in",
        "on", "for", "with", "about", "behind",
        "how", "why", "when", "where", "who",
        "which", "can", "could", "would", "should",
        "do", "does", "did", "tell", "me",
        "explain", "describe", "give"
    }

    def __init__(self):
        self.memory = ObsidianMemory()

    def extract_keywords(self, query):

        words = re.findall(r"[a-zA-Z0-9]+", query.lower())

        keywords = [
            word for word in words
            if word not in self.STOPWORDS and len(word) > 2
        ]

        return list(dict.fromkeys(keywords))

    def search_and_rank(self, query):

        keywords = self.extract_keywords(query)

        if not keywords:
            return []

        scores = defaultdict(float)
        matched_terms = defaultdict(set)

        # Search each meaningful keyword independently
        for keyword in keywords:

            results = self.memory.search_notes(
                keyword,
                limit=20
            )

            if not isinstance(results, list):
                continue

            for result in results:

                path = result.get("filename")

                if not path:
                    continue

                score = float(result.get("score", 0))

                scores[path] += score
                matched_terms[path].add(keyword)

        # Rank by keyword coverage, then search score
        ranked = sorted(
            scores.keys(),
            key=lambda path: (
                len(matched_terms[path]),
                scores[path]
            ),
            reverse=True
        )

        return ranked

    def retrieve(
        self,
        query,
        max_notes=5,
        max_chars_per_note=4000
    ):

        ranked_paths = self.search_and_rank(query)

        retrieved_notes = []

        for path in ranked_paths[:max_notes]:

            try:
                content = self.memory.read_note(path)

                if not content.strip():
                    continue

                content = content[:max_chars_per_note]

                retrieved_notes.append(
                    f"## Source: {path}\n\n{content}"
                )

            except Exception as error:
                print(f"Could not read {path}: {error}")

        if not retrieved_notes:
            return "No relevant memories found."

        return "\n\n---\n\n".join(retrieved_notes)


if __name__ == "__main__":

    retriever = MemoryRetriever()

    print("Venus Memory Retrieval")
    print("----------------------")

    while True:

        query = input(
            "\nWhat would you like Venus to remember? "
        )

        if query.lower() in ("exit", "quit"):
            break

        print("\nExtracted keywords:")
        print(retriever.extract_keywords(query))

        context = retriever.retrieve(query)

        print("\n--- RETRIEVED MEMORY ---\n")
        print(context)
