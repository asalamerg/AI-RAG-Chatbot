from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any

from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.chat_service import generate_chat_response

router = APIRouter()

# Step 8: Connect RAG to the API endpoint
# This router acts as the entrypoint for users' messages.
# It receives validations from schemas and forwards logic to `chat_service`.

@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    """
    Submit a query to the global AI Chatbot.
    
    The request must include a `session_id` for conversation memory.
    """
    try:
        # Pass the validated request down to the service layer for business logic.
        response = await generate_chat_response(request)
        return response
    except Exception as e:
        # Catch unexpected errors and return a clean 500 response.
        raise HTTPException(status_code=500, detail=f"Chatbot error: {str(e)}")
