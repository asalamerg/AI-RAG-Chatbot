from pydantic import BaseModel, Field
from typing import List, Optional, Any

# Step 2: Define Request and Response Schemas
# Using Pydantic for input validation ensures that the JSON payloads sent
# by clients (Postman, Frontend) are strongly typed and correct before processing.

class ChatMessage(BaseModel):
    role: str = Field(..., description="The role of the message sender (user or assistant)")
    content: str = Field(..., description="The content of the message")

class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Unique identifier for the user session")
    question: str = Field(..., min_length=1, max_length=1000, description="The user's query")
    history: List[ChatMessage] = Field(default=[], description="Previous conversation context")

class SourceDocument(BaseModel):
    page_content: str
    metadata: dict[str, Any]

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceDocument] = []
