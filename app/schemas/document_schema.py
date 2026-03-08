from pydantic import BaseModel, Field

class DocumentIngestRequest(BaseModel):
    file_path: str = Field(..., description="Path or URL to the document to ingest")
    doc_type: str = Field("pdf", description="Type of the document (pdf, txt, etc.)")

class DocumentIngestResponse(BaseModel):
    status: str = Field(..., description="Ingestion status")
    chunks_processed: int = Field(0, description="Number of chunks processed from the document")
    message: str = Field(..., description="Details regarding the ingestion")
