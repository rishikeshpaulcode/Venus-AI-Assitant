# Venus — Local AI Personal Assistant

**A lightweight, privacy-focused, local AI assistant powered by open-source language models.**

Venus is a personal AI assistant designed to run locally on your computer. It combines local large language models, semantic search, and a personal knowledge base to help with learning, research, knowledge management, and everyday productivity.

The goal is to build a practical personal AI assistant that maintains access to your knowledge and context without relying on cloud-based AI subscriptions for everyday tasks.

---

## Features

### 1. Multiple AI Modes

Venus uses a slash-command-based mode router to handle different types of requests.

|Mode|Description|Status|
|---|---|---|
|`/explain`|Explains concepts, technologies, and technical topics. This is the default mode.|Implemented|
|`/memory`|Retrieves relevant information from the Obsidian knowledge base using semantic search.|Implemented|
|`/think`|Handles complex reasoning, brainstorming, and problem-solving tasks.|Implemented|
|`/generate`|Generates structured Markdown documents and supports iterative refinement.|Implemented|
|`/save-session`|Saves summaries of conversations to Obsidian.|Planned|
|`/update-vault`|Creates, modifies, and deletes Obsidian notes with user approval.|Planned|

### 2. Obsidian as Persistent Memory

Venus uses an existing Obsidian vault as its personal knowledge base.

- Connects to Obsidian through the Local REST API plugin.
    
- Searches and retrieves relevant notes.
    
- Reads existing Markdown files.
    
- Uses retrieved information to provide context-aware responses.
    
- References source notes using Obsidian wikilinks.
    
- Supports incremental indexing of the knowledge base.
    

### 3. Retrieval-Augmented Generation (RAG)

Venus implements a RAG pipeline to retrieve relevant information before generating responses.

The pipeline consists of:

1. Discovering Markdown files in the Obsidian vault.
    
2. Splitting documents into manageable, overlapping chunks.
    
3. Generating vector embeddings.
    
4. Storing embeddings and metadata in ChromaDB.
    
5. Performing semantic similarity searches.
    
6. Passing relevant retrieved context to the local LLM.
    

Additional indexing capabilities include:

- SHA-256-based document change detection.
    
- Incremental indexing of modified notes.
    
- Removal of deleted notes from the vector database.
    
- Sentence-aware chunking with contextual overlap.
    

### 4. Markdown Generation

The `/generate` mode can:

- Generate structured Markdown documents.
    
- Organize information using headings, lists, tables, and code blocks.
    
- Refine previously generated drafts through follow-up prompts.
    
- Start a completely new draft using `new:`.
    
- Save generated documents directly to Obsidian after explicit user approval.
    

**Approval-based saving:**

Venus follows a confirmation workflow before modifying the vault:

1. Requests permission to save.
    
2. Collects the destination folder and filename.
    
3. Displays the proposed destination.
    
4. Requests final confirmation.
    
5. Creates the note only after approval.
    

Existing notes are protected against accidental overwriting.

### 5. Local Language Models

Venus uses Ollama to run language models locally.

Different models are assigned to different modes:

|Model|Purpose|
|---|---|
|`venus-instruct`|General explanations, memory retrieval, and Markdown generation|
|`venus`|Complex reasoning and brainstorming|
|`nomic-embed-text`|Generating embeddings for semantic search|

This separation allows Venus to use different model configurations depending on the task.

---

## Technology Stack

|Component|Technology|Purpose|
|---|---|---|
|LLM Runtime|Ollama|Running local language models|
|Language Models|Qwen3 4B|Text generation and reasoning|
|Embedding Model|nomic-embed-text|Text embeddings|
|Backend|Python|Application logic and orchestration|
|Vector Database|ChromaDB|Persistent vector storage|
|Knowledge Base|Obsidian|Personal knowledge management|
|API Integration|Obsidian Local REST API|Reading and writing vault contents|
|Chat Interface|Open WebUI|User interaction|
|Dependency Management|uv|Python environment and dependency management|

---

## Architecture

Venus follows a modular architecture in which different components handle specific responsibilities.

```
                  USER
                    |
                    v
              Open WebUI
                    |
                    v
             Venus Backend
                    |
                    v
               Mode Router
                    |
        +-----------+-----------+
        |           |           |
        v           v           v
     Explain      Memory      Think
        |           |           |
        |           v           |
        |      Semantic Search  |
        |           |           |
        |           v           |
        |        ChromaDB       |
        |           |           |
        |           v           |
        |       Embeddings      |
        |           |           |
        +-----------+-----------+
                    |
                    v
                Ollama
                    |
                    v
              Local LLMs

       Generate Mode
            |
            v
      Markdown Draft
            |
            v
     User Approval
            |
            v
      Obsidian API
            |
            v
       Obsidian Vault
```

---

## Project Structure

```
Venus/
│
├── core/
│   ├── assistant.py
│   ├── main.py
│   ├── mode_router.py
│   │
│   ├── modes/
│   │   ├── __init__.py
│   │   ├── memory.py
│   │   ├── explain.py
│   │   ├── think.py
│   │   └── generate.py
│   │
│   ├── embedding.py
│   ├── vector_store.py
│   ├── indexer.py
│   ├── semantic_search.py
│   │
│   ├── chroma_db/
│   ├── .env
│   ├── .gitignore
│   ├── pyproject.toml
│   └── uv.lock
│
└── README.md
```

---

## Getting Started

### Prerequisites

- Windows (current development environment).
    
- Python 3.12+
    
- [Ollama](https://ollama.com/)
    
- [Obsidian](https://obsidian.md/)
    
- [Open WebUI](https://github.com/open-webui/open-webui)
    
- [uv](https://docs.astral.sh/uv/)
    

### 1. Clone the Repository

```
git clone <repository-url>
cd Venus
```

### 2. Install Dependencies

```
cd core
uv sync
```

### 3. Download Required Models

```
ollama pull qwen3:4b
ollama pull qwen3:4b-instruct
ollama pull nomic-embed-text
```

Create the custom Venus models using the corresponding Ollama Modelfiles.

### 4. Configure Obsidian

1. Create or select an Obsidian vault.
    
2. Install the Local REST API community plugin.
    
3. Enable the HTTPS API server.
    
4. Configure the API key.
    
5. Download the API certificate.
    

### 5. Configure Environment Variables

Create a `.env` file inside the `core` directory:

```
OBSIDIAN_API_KEY=your_api_key
OBSIDIAN_API_URL=https://127.0.0.1:27124
OBSIDIAN_VAULT_PATH=your_obsidian_vault_path
```

Place the Obsidian API certificate in the expected project directory.

**Security:** Never commit `.env` files, API keys, or private certificates to GitHub.

### 6. Run Venus

Start Ollama, Obsidian, and Open WebUI.

Then run:

```
uv run python assistant.py
```

---

## Usage

Venus supports slash commands at the beginning of a prompt.

|Command|Example|
|---|---|
|Default|`Explain how transformers work.`|
|`/explain`|`/explain What is gradient descent?`|
|`/memory`|`/memory What are my current projects?`|
|`/think`|`/think Compare two possible architectures for my application.`|
|`/generate`|`/generate Create a structured Markdown note explaining cosine similarity.`|

### Refining Generated Documents

```
/generate Create a note explaining Retrieval Augmented Generation.

/generate Add a section explaining agentic RAG.

/generate Make the architecture section more detailed.

/generate Save the draft.
```

Venus maintains the current draft during the running session and supports approval-based saving to Obsidian.

To start a completely new document:

```
/generate new: Create a structured Markdown note explaining cosine similarity.
```

---

## Design Principles

Venus is being developed around the following principles:

- **Local-first:** Run language models and process personal knowledge locally.
    
- **Privacy:** Keep personal knowledge within the user's own environment.
    
- **Modularity:** Separate routing, memory, retrieval, and generation responsibilities.
    
- **Context awareness:** Retrieve relevant information instead of loading the entire knowledge base.
    
- **User control:** Require explicit approval before writing to the knowledge base.
    
- **Resource efficiency:** Prefer lightweight models suitable for consumer hardware.
    

---

## Roadmap

- Local LLM integration using Ollama.
    
- Obsidian REST API integration.
    
- Vector database setup using ChromaDB.
    
- Document indexing and incremental synchronization.
    
- Semantic search and RAG pipeline.
    
- Modular mode router.
    
- Explain mode.
    
- Memory mode.
    
- Reasoning mode.
    
- Markdown generation and refinement.
    
- Approval-based Markdown saving.
    
- Conversation session persistence.
    
- Session summarization and `/save-session`.
    
- Full Obsidian CRUD integration through `/update-vault`.
    
- Improved conversation and draft management.
    
- File and document ingestion.
    
- Further improvements to retrieval quality.
    

---

## Project Status

Venus is an actively developed personal project. Its core local inference, memory retrieval, reasoning, explanation, and Markdown generation workflows are functional.

Some features described in the roadmap are still under development.

---

## License

Released under the [MIT License](https://github.com/rishikeshpaulcode/Venus-AI-Assitant/blob/main/LICENSE).