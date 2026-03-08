from app.schemas.document_schema import DocumentIngestResponse
from rag.loader import process_document
from rag.vectorstore import add_documents_to_store

async def process_and_ingest_document(file_path: str) -> DocumentIngestResponse:
    """
    Ingests a document through the RAG pipeline.
    
    1. Parses and chunks the document (PDF, Text).
    2. Generates embeddings from the chunks and stores them in FAISS.
    """
    
    # Load and split the document using LangChain's tools
    chunks = process_document(file_path)
    
    if not chunks:
        return DocumentIngestResponse(
            status="failed",
            chunks_processed=0,
            message="No text could be extracted from the document."
        )
    
    # Send chunks to the vector database to embed and store
    add_documents_to_store(chunks)

    return DocumentIngestResponse(
        status="success",
        chunks_processed=len(chunks),
        message=f"Successfully ingested {len(chunks)} chunks from {file_path}."
    )
