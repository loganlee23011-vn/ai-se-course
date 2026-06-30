import os
import sys

import glob  # For finding all markdown files
from typing import List, Dict

# --- Configuration ---
DOCS_DIR = "docs"
CHROMA_DB_PATH = "chroma_db"

# Using a local, fast, and good quality embedding model
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"  # Good balance of size/performance


def load_documents(directory: str) -> List[Dict[str, str]]:
    """Loads all markdown files from a directory."""
    documents = []

    # Use glob to find all .md files in the specified directory
    markdown_files = glob.glob(os.path.join(directory, "*.md"))

    for file_path in markdown_files:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        documents.append(
            {
                "content": content,
                "source": os.path.basename(file_path),
            }
        )

    print(f"Loaded {len(documents)} documents from '{directory}'.")
    return documents


def chunk_document(
    document_content: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> List[str]:
    """
    A simple fixed-size chunking strategy.

    For production, consider more sophisticated semantic or
    structure-aware chunking.
    """
    chunks = []
    words = document_content.split()  # Simple word-based split

    current_chunk_words = []

    for word in words:
        current_chunk_words.append(word)

        if len(current_chunk_words) >= chunk_size:
            chunks.append(" ".join(current_chunk_words[:chunk_size]))

            current_chunk_words = current_chunk_words[
                chunk_size - chunk_overlap :
            ]  # Keep overlap

    if current_chunk_words:  # Add any remaining words
        chunks.append(" ".join(current_chunk_words))

    return chunks


def build_vector_db(documents: List[Dict[str, str]]):
    """
    Chunks documents, creates embeddings,
    and stores them in ChromaDB.
    """

    # 1. Initialize Embedding Model (local) and ChromaDB Client
    print(f"Initializing embedding model: {EMBEDDING_MODEL_NAME}...")

    # Import lazily so the module can be inspected and meaningful error
    # messages shown if torch/chromadb is missing or fails to load
    try:
        import chromadb
        from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

        # This will download the model the first time it's run.
        # Use chromadb's own wrapper so the embedding function satisfies
        # chromadb's EmbeddingFunction interface (name(), get_config(), etc.)
        embedding_function = SentenceTransformerEmbeddingFunction(
            model_name=EMBEDDING_MODEL_NAME
        )
    except ImportError as e:
        print("Error: required Python package not found:", e)
        print("Install dependencies with: python -m pip install -r requirements.txt")
        sys.exit(1)
    except OSError as e:
        # Often a DLL load error from torch (c10.dll) surfaces as OSError
        print("OS error while loading native libraries:", e)
        print("If this mentions c10.dll or a similar DLL, try installing a CPU build of PyTorch:")
        print("  python -m pip uninstall -y torch torchvision torchaudio")
        print("  python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu")
        print("Also ensure the Microsoft Visual C++ Redistributable is installed (x64).")
        sys.exit(1)

    # 2. Initialize ChromaDB Client
    try:
        # ChromaDB will store its data in the 'chroma_db' directory
        client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

        # Create or get a collection.
        # The collection name also specifies the embedding function.
        collection = client.get_or_create_collection(
            name="payment_service_docs",
            embedding_function=embedding_function,
        )
    except ImportError as e:
        print("Error: chromadb package not found:", e)
        print("Install dependencies with: python -m pip install -r requirements.txt")
        sys.exit(1)

    # 3. Process and Store Documents
    print("Processing and storing documents in vector database...")

    document_ids = []
    document_contents = []
    document_metadatas = []

    chunk_counter = 0

    for doc in documents:
        # We'll use a slightly smaller chunk size here
        # as the documents are concise
        chunks = chunk_document(
            doc["content"],
            chunk_size=150,
            chunk_overlap=20,
        )

        for i, chunk in enumerate(chunks):
            doc_id = f"{doc['source']}_chunk_{i}"

            document_ids.append(doc_id)
            document_contents.append(chunk)

            document_metadatas.append(
                {
                    "source": doc["source"],
                    "chunk_index": i,
                    "original_doc_length": len(doc["content"]),
                }
            )

            chunk_counter += 1

    # Add chunks to the collection.
    # ChromaDB will automatically embed them
    # using the configured function.
    collection.add(
        ids=document_ids,
        documents=document_contents,
        metadatas=document_metadatas,
    )

    print(f"Successfully added {chunk_counter} chunks to the vector database.")
    print(f"Vector database created/updated at: {CHROMA_DB_PATH}")


if __name__ == "__main__":
    print("--- RAG Indexing Phase ---")

    # Ensure docs directory exists
    if not os.path.exists(DOCS_DIR):
        print(
            f"Error: Documentation directory '{DOCS_DIR}' not found. "
            "Please create it and add .md files."
        )
        exit(1)

    all_documents = load_documents(DOCS_DIR)

    build_vector_db(all_documents)

    print("\nIndexing complete. The vector database is ready for queries.")