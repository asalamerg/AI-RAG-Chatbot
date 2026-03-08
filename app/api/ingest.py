from fastapi import APIRouter, HTTPException, UploadFile, File
from app.schemas.document_schema import DocumentIngestResponse
from app.services.ingest_service import process_and_ingest_document
import os
import shutil

router = APIRouter()

# Step 4.2: Expose an API endpoint for Document Ingestion
# Allows uploading files securely which will then be parsed and embedded.

@router.post("/", response_model=DocumentIngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    """
    Upload a document (PDF, TXT) to be ingested into the RAG Pipeline's vector database.
    """
    try:
        # For a production system, we'd store files in AWS S3 or Google Cloud Storage.
        # For this setup, we store them temporarily in a local directory.
        doc_dir = "data/documents"
        os.makedirs(doc_dir, exist_ok=True)
        file_path = os.path.join(doc_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Send path to the ingestion service
        result = await process_and_ingest_document(file_path)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to ingest document: {str(e)}")
