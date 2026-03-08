import os
from typing import List
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from rag.embeddings import get_embeddings

# Step 6: Create the vector database
# FAISS works incredibly well for standalone, highly-performant vector retrieval.
# In a Kubernetes cluster or multi-node setup, Pinecone or Qdrant would be preferred,
# but FAISS allows local serialization which is perfect for demonstrating the architecture.

FAISS_INDEX_PATH = "data/faiss_index"

def get_vectorstore() -> FAISS:
    """
    Loads or creates a FAISS vector database.
    """
    embeddings = get_embeddings()
    
    if os.path.exists(FAISS_INDEX_PATH) and os.listdir(FAISS_INDEX_PATH):
        # Load an existing FAISS index containing previously ingested documents
        return FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    else:
        # Create an empty VectorStore. Here we use a dummy document to bypass initialization constraint.
        # In production, initialization can be delayed until the first document is uploaded.
        empty_doc = [Document(page_content="System initialized. Empty vector store attached.", metadata={"source": "system"})]
        vs = FAISS.from_documents(empty_doc, embeddings)
        os.makedirs(FAISS_INDEX_PATH, exist_ok=True)
        vs.save_local(FAISS_INDEX_PATH)
        return vs

def add_documents_to_store(chunks: List[Document]):
    """
    Embeds text chunks and saves them into the persistent FAISS index.
    """
    vectorstore = get_vectorstore()
    
    # Generate vectors and add chunks to index
    vectorstore.add_documents(chunks)
    
    # Save the updated index back to disk so changes persist across restarts
    vectorstore.save_local(FAISS_INDEX_PATH)
