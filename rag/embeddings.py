import os
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv(override=True)

# Step 5: Implement embeddings
# We use HuggingFace sentence-transformers for embeddings.
# This runs fully locally (no API calls), avoids all API quota/version issues,
# and is highly accurate for semantic similarity search.

def get_embeddings():
    """
    Returns an embedding model to convert text chunks into dense vectors.
    Uses HuggingFace all-MiniLM-L6-v2 which is fast, free, and runs locally.
    """
    print("Using HuggingFace embeddings (sentence-transformers/all-MiniLM-L6-v2).")
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
