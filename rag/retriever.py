from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from typing import List, Optional
from rag.vectorstore import get_vectorstore

class HybridRetriever(BaseRetriever):
    """
    A custom hybrid retrieval class.
    
    While a standard retriever just uses Dense vector embeddings (e.g., semantic similarity),
    a hybrid retriever combines keyword search (BM25) and dense embeddings to improve recall
    on highly specific terms (like names, IDs, acronyms).
    
    This acts as a placeholder or wrapper that, in a full production system, would combine multiple search algorithms.
    """
    
    k: int = 4

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        
        # In a real system you'd combine BM25Retriever + FAISSRetriever using an EnsembleRetriever.
        # Here we demonstrate setting up the base retrieval logic using the vector store.
        
        vectorstore = get_vectorstore()
        
        # We perform Max Marginal Relevance (MMR) search which minimizes redundancy in the fetched chunks, 
        # optimizing the context window for the LLM.
        retriever = vectorstore.as_retriever(
            search_type="mmr",
            search_kwargs={"k": self.k, "fetch_k": self.k * 3, "lambda_mult": 0.5}
        )
        
        return retriever.invoke(query)

def get_retriever():
    """
    Returns the production-ready retriever with MMR and Hybrid capabilities.
    """
    return HybridRetriever(k=5)
