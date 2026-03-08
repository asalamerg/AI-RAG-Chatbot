#استقبال الطلبات


from fastapi import APIRouter
from pydantic  import BaseModel
from app.schemas_chat import ChatRequest, ChatResponse


router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    message = request.message

    return {
        "answer": message,
        "confidence": 1.0
    }