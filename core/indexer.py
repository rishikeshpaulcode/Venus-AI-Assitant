
import re
import os
import hashlib
from pathlib import Path

from dotenv import load_dotenv

from embedding import EmbeddingEngine
from vector_store import VectorStore


load_dotenv()

VAULT_PATH = os.getenv("OBSIDIAN_VAULT_PATH")


class ObsidianIndexer:

    def __init__(self):
        if not VAULT_PATH:
            raise RuntimeError("Obsidian vault path is missing from .env")

        self.vault = Path(VAULT_PATH)

        if not self.vault.is_dir():
            raise RuntimeError(f"Vault directory not found: {self.vault}")

        self.embedding_engine = EmbeddingEngine()
        self.vector_store = VectorStore()

    def get_notes(self):
        return [
            path for path in self.vault.rglob("*.md")
            if not any(
                part.startswith(".")
                for part in path.relative_to(self.vault).parts
            )
        ]

    @staticmethod
    def get_file_hash(content):
        return hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

    
    @staticmethod
    def chunk_text(content, max_chars=1200, overlap_sentences=2):

        if overlap_sentences < 0:
            raise ValueError("Overlap cannot be negative.")

        chunks = []
        current_sentences = []
        current_length = 0

        # Split text into paragraphs and then sentences.
        sentences = []

        for paragraph in content.splitlines():
            paragraph = paragraph.strip()

            if not paragraph:
                continue

            parts = re.split(r'(?<=[.!?])\s+', paragraph)

            for part in parts:
                part = part.strip()

                if not part:
                    continue

                # Fallback for exceptionally long sentences.
                if len(part) > max_chars:
                    if current_sentences:
                        chunks.append("\n".join(current_sentences))
                        current_sentences = []
                        current_length = 0

                    start = 0

                    while start < len(part):
                        end = start + max_chars
                        chunks.append(part[start:end])

                        if end >= len(part):
                            break

                        start = end

                    continue

                sentences.append(part)

        for sentence in sentences:

            separator_length = 1 if current_sentences else 0

            if current_length + separator_length + len(sentence) <= max_chars:
                current_sentences.append(sentence)
                current_length += separator_length + len(sentence)

            else:
                # Save the completed chunk.
                chunks.append("\n".join(current_sentences))

                # Carry the last one or two sentences forward.
                overlap = current_sentences[-overlap_sentences:] if overlap_sentences else []

                current_sentences = []
                current_length = 0

                # Add overlapping sentences if they fit.
                for previous_sentence in overlap:
                    required = len(previous_sentence) + (
                        1 if current_sentences else 0
                    )

                    if current_length + required <= max_chars:
                        current_sentences.append(previous_sentence)
                        current_length += required

                # Add the new sentence.
                required = len(sentence) + (
                    1 if current_sentences else 0
                )

                if current_length + required <= max_chars:
                    current_sentences.append(sentence)
                    current_length += required
                else:
                    current_sentences = [sentence]
                    current_length = len(sentence)

        if current_sentences:
            chunks.append("\n".join(current_sentences))

        return chunks


    def index_note(self, note_path, content, file_hash):
        relative_path = note_path.relative_to(
            self.vault
        ).as_posix()

        chunks = self.chunk_text(content)

        if not chunks:
            return 0

        ids = []
        documents = []
        embeddings = []
        metadatas = []

        for index, chunk in enumerate(chunks):
            embedding = self.embedding_engine.generate_embedding(chunk)

            ids.append(f"{relative_path}::chunk::{index}")
            documents.append(chunk)
            embeddings.append(embedding)

            metadatas.append({
                "source": relative_path,
                "chunk_index": index,
                "file_hash": file_hash
            })

        self.vector_store.add_documents(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(chunks)

    def index_vault(self):
        notes = self.get_notes()

        print(f"Found {len(notes)} Markdown notes.\n")

        current_sources = {
            note.relative_to(self.vault).as_posix()
            for note in notes
        }

        indexed_sources = self.vector_store.get_all_sources()

        total_chunks = 0
        new_count = 0
        modified_count = 0
        skipped_count = 0
        deleted_count = 0

        # Process new and modified notes.
        for note in notes:
            try:
                relative_path = note.relative_to(
                    self.vault
                ).as_posix()

                content = note.read_text(encoding="utf-8")
                file_hash = self.get_file_hash(content)

                existing_metadata = (
                    self.vector_store.get_note_metadata(relative_path)
                )

                if existing_metadata and (
                    existing_metadata.get("file_hash") == file_hash
                ):
                    skipped_count += 1
                    print(f"Unchanged: {relative_path}")
                    continue

                if existing_metadata:
                    self.vector_store.delete_by_source(relative_path)
                    modified_count += 1
                    print(f"Updated: {relative_path}")
                else:
                    new_count += 1
                    print(f"New: {relative_path}")

                count = self.index_note(
                    note,
                    content,
                    file_hash
                )

                total_chunks += count

            except Exception as error:
                print(f"Failed: {note.name} - {error}")

        # Remove notes deleted from the vault.
        deleted_sources = indexed_sources - current_sources

        for source in deleted_sources:
            try:
                self.vector_store.delete_by_source(source)
                deleted_count += 1
                print(f"Deleted: {source}")

            except Exception as error:
                print(f"Failed to delete {source}: {error}")

        print("\nSynchronization completed.")
        print(f"New notes: {new_count}")
        print(f"Modified notes: {modified_count}")
        print(f"Unchanged notes: {skipped_count}")
        print(f"Deleted notes: {deleted_count}")
        print(f"New chunks processed: {total_chunks}")
        print(
            f"Total documents in ChromaDB: "
            f"{self.vector_store.count()}"
        )


if __name__ == "__main__":
    indexer = ObsidianIndexer()
    indexer.index_vault()
