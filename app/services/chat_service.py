from app.schemas.chat_schema import ChatRequest, ChatResponse, SourceDocument
from rag.pipeline import get_rag_chain
from rag.retriever import get_retriever
import asyncio
from functools import partial


async def generate_chat_response(request: ChatRequest) -> ChatResponse:
    """
    Service layer: calls the RAG chain synchronously via run_in_executor
    to avoid blocking FastAPI's async event loop.
    """
    rag_chain = get_rag_chain()
    retriever = get_retriever()

    loop = asyncio.get_event_loop()

    # Invoke synchronously in a thread pool to avoid blocking
    invoke_fn = partial(
        rag_chain.invoke,
        {"input": request.question},
        config={"configurable": {"session_id": request.session_id}}
    )
    answer = await loop.run_in_executor(None, invoke_fn)

    # Retrieve source documents separately for the response
    retrieve_fn = partial(retriever.invoke, request.question)
    source_docs = await loop.run_in_executor(None, retrieve_fn)

    # answer is a str from StrOutputParser
    if isinstance(answer, dict):
        answer_text = answer.get("answer", str(answer))
    else:
        answer_text = str(answer)

    sources = [
        SourceDocument(page_content=doc.page_content, metadata=doc.metadata)
        for doc in source_docs
    ]

    return ChatResponse(answer=answer_text, sources=sources)
