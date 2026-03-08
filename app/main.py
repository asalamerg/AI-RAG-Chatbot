from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router as chat_router
from app.api.ingest import router as ingest_router

# Step 1: Create the backend API using FastAPI
# Setting up the main FastAPI application instance.
# Here we define the metadata for the API, CORS settings, and include Routers.

app = FastAPI(
    title="Global AI Chatbot API",
    description="A production-ready RAG-based AI platform using FastAPI, LangChain, and FAISS.",
    version="1.0.0",
)

# Configure Cross-Origin Resource Sharing (CORS) to allow frontend clients to communicate
# with the API from different domains, essential for a global system.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to specific frontend domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routing modules for modularity
app.include_router(chat_router, prefix="/api/v1/chat", tags=["Chat"])
app.include_router(ingest_router, prefix="/api/v1/ingest", tags=["Document Ingestion"])

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring systems (e.g., Kubernetes liveness probes)."""
    return {"status": "ok"}



