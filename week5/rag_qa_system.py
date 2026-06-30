import os
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
import google.generativeai as genai
from dotenv import load_dotenv
from typing import List, Dict

# --- Configuration ---
load_dotenv()  # Load GOOGLE_API_KEY

CHROMA_DB_PATH = "chroma_db"

# Must be the SAME as used in rag_builder.py
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


def get_gemini_response(prompt_text: str, system_instruction: str) -> str:
    """Sends an augmented prompt to Gemini and returns its response."""

    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system_instruction,
        generation_config=genai.GenerationConfig(
            temperature=0.2,  # Low temperature for factual responses
            max_output_tokens=1024,
        ),
    )

    response = model.generate_content(prompt_text)

    return response.text


def retrieve_relevant_chunks(query_text: str, k: int = 3) -> List[str]:
    """
    Embeds the user query and retrieves the top-k
    most relevant document chunks from the vector database.
    """

    # 1. Initialize Embedding Model (local)
    # MUST BE THE SAME MODEL
    embedding_function = SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL_NAME
    )

    # 2. Initialize ChromaDB Client
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

    collection = client.get_collection(
        name="payment_service_docs",
        embedding_function=embedding_function,
    )

    # 3. Search the vector database (collection embeds the query itself)
    results = collection.query(
        query_texts=[query_text],
        n_results=k,
        include=[
            "documents",
            "distances",
        ],  # Include document content and distance score
    )

    retrieved_chunks = (
        results["documents"][0]
        if results["documents"]
        else []
    )

    print(f"Retrieved {len(retrieved_chunks)} relevant chunks.")

    return retrieved_chunks


def rag_query(user_question: str) -> str:
    """
    Performs a RAG query:
    retrieves relevant chunks and generates a grounded answer.
    """

    # 1. Retrieve relevant documents (chunks)
    relevant_chunks = retrieve_relevant_chunks(
        user_question,
        k=3,
    )

    if not relevant_chunks:
        return (
            "I could not find any relevant information "
            "in the knowledge base to answer your question."
        )

    # 2. Construct the Augmented Prompt
    context_str = "\n---\n".join(relevant_chunks)

    rag_system_instruction = """
You are a highly helpful and concise assistant for software engineers,
specializing in the Payment Service API documentation.

Your goal is to answer questions based ONLY on the provided CONTEXT.

If the answer is NOT explicitly available in the provided context,
state that you do not have enough information in the documentation.

Do NOT make up answers.
"""

    augmented_prompt = f"""
CONTEXT:

{context_str}

USER QUESTION:

{user_question}

Based on the provided CONTEXT, answer the USER QUESTION.
"""

    # 3. Send Augmented Prompt to Gemini for Generation
    print("\n--- Sending Augmented Prompt to LLM ---")

    print(
        f"Augmented Prompt (first 500 chars):\n"
        f"'{augmented_prompt[:500]}...'"
    )

    llm_answer = get_gemini_response(
        augmented_prompt,
        rag_system_instruction,
    )

    return llm_answer


if __name__ == "__main__":
    print("--- RAG Querying Phase ---")

    print(
        "Ask questions about the Payment Service "
        "documentation. Type 'quit' to exit."
    )

    # Ensure chroma_db exists
    if not os.path.exists(CHROMA_DB_PATH):
        print(
            f"Error: Vector database not found at "
            f"'{CHROMA_DB_PATH}'. Please run rag_builder.py first."
        )
        exit(1)

    while True:
        question = input("\nYour Question: ").strip()

        if question.lower() == "quit":
            break

        if not question:
            continue

        answer = rag_query(question)

        print(f"\nAI Answer (Grounded):\n{answer}")