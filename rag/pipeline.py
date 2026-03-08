import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document
from dotenv import load_dotenv
from typing import List

from rag.retriever import get_retriever
from app.database.session_store import get_session_history

load_dotenv(override=True)


def get_llm():
    """Returns the Groq Llama 3.3 70B model for fast and high-quality inference."""
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.2,
    )


def format_docs(docs: List[Document]) -> str:
    return "\n\n".join(doc.page_content for doc in docs)


def get_rag_chain():
    """
    Builds a conversational RAG chain using LCEL (LangChain Expression Language)
    which is the standard in LangChain 1.x / 0.3+.
    """
    llm = get_llm()
    retriever = get_retriever()

    # 1. Contextualize the user question relative to chat history
    contextualize_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Given a chat history and the latest user question, "
         "reformulate it as a standalone question. Return it as-is if already standalone."),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])

    # Rephrase the question (history-aware), then retrieve
    history_aware_retriever = (
        contextualize_prompt | llm | StrOutputParser()
        | (lambda q: retriever.invoke(q))
    )

    # 2. QA prompt
    qa_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a helpful AI assistant. Answer using only the provided context.\n"
         "If you don't know, say so. Do not hallucinate.\n\nContext:\n{context}"),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])

    # 3. Full RAG chain: retrieve → format → generate
    rag_chain = (
        RunnablePassthrough.assign(
            context=lambda x: format_docs(history_aware_retriever.invoke({
                "input": x["input"],
                "chat_history": x.get("chat_history", [])
            })),
        )
        | qa_prompt
        | llm
        | StrOutputParser()
    )

    # 4. Wrap output in a dict so chat_service can access "answer"
    def chain_with_answer(inputs):
        answer = rag_chain.invoke(inputs)
        # Also expose context for sources (re-retrieve for metadata)
        context_docs = retriever.invoke(inputs["input"])
        return {"answer": answer, "context": context_docs}

    # 5. Add session memory
    conversational_chain = RunnableWithMessageHistory(
        rag_chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history",
    )

    return conversational_chain
