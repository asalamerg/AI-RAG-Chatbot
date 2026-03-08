import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from typing import List

# Step 4: Build the document ingestion pipeline
# We support loading different file formats. We extract text and chunk it
# so it fits into the LLM context window efficiently and yields better retrieval.

def process_document(file_path: str) -> List[Document]:
    """
    Load a document from disk and split it into semantic chunks.
    """
    
    # 1. Load the document based on its extension
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == ".pdf":
        loader = PyPDFLoader(file_path)
    elif ext == ".txt":
        loader = TextLoader(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")
        
    docs = loader.load()
    
    # 2. Advanced Chunking Strategy
    # Using RecursiveCharacterTextSplitter helps keep sentences and paragraphs intact.
    # We use a chunk size of 1000 characters with an overlap of 200 to maintain context across boundary chunks.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        add_start_index=True, # Helps track where the chunk came from in the original source
    )
    
    chunks = text_splitter.split_documents(docs)
    
    # 3. Add extra metadata for filtering (Advanced Feature)
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = i
        chunk.metadata["source_file"] = os.path.basename(file_path)
        
    return chunks
