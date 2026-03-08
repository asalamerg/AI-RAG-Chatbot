# Global AI Chatbot Architecture

## 1. Full Architecture Diagram

```mermaid
graph TD
    %% Define Node Colors and Shapes
    classDef client fill:#f9f,stroke:#333,stroke-width:2px;
    classDef api fill:#bbf,stroke:#333,stroke-width:2px;
    classDef rag fill:#dfd,stroke:#333,stroke-width:2px;
    classDef db fill:#fdd,stroke:#333,stroke-width:2px;
    classDef external fill:#ffd,stroke:#333,stroke-width:2px;

    %% Client Layer
    subgraph Clients ["Client Layer (Global)"]
        Web[Web Frontend / React]:::client
        App[Mobile App]:::client
        Postman[Postman / API Clients]:::client
    end

    %% Load Balancer / API Gateway
    LB[Global Load Balancer / K8s Ingress]:::api
    
    %% Application Layer
    subgraph AppLayer ["FastAPI Services (Dockerized)"]
        Router[API Routers: /chat, /ingest]:::api
        ChatService[Chat Logic & Session]:::api
        IngestService[File Processing Logic]:::api
    end

    %% RAG Processing Pipeline
    subgraph RAGLayer ["RAG Core (LangChain)"]
        Loader[Document Loaders & Splitter]:::rag
        Embedder[Embedding Model: OpenAI / Local]:::rag
        Retriever[Hybrid MMR Retriever]:::rag
        Prompt[Context & History Prompts]:::rag
        Chain[Conversational RAG Chain]:::rag
    end

    %% Storage Layer
    subgraph Storage ["Persistent Storage"]
        VectorDB[(FAISS / Pinecone Index)]:::db
        SQLMem[(Memory & Session DB)]:::db
        DocStore[(Raw S3 / Disk Storage)]:::db
    end

    %% External LLMs
    LLM[OpenAI GPT-4o / Local LLM]:::external

    %% Connect User Flow
    Web --> LB
    App --> LB
    Postman --> LB

    %% Connect Ingestion Flow
    LB --> Router
    Router -->|POST /ingest| IngestService
    IngestService --> Loader
    Loader --> DocStore
    Loader --> Embedder
    Embedder --> VectorDB

    %% Connect Chat Flow
    Router -->|POST /chat| ChatService
    ChatService --> SQLMem
    ChatService --> Chain
    Chain --> Retriever
    Retriever --> VectorDB
    VectorDB -->|Top-K Context| Chain
    Chain --> Prompt
    Prompt --> LLM
    LLM -->|Streaming Response| ChatService
    ChatService --> Router
```

## 2. Example API Requests

**Request 1: Ingesting a Document (Postman / cURL)**
```bash
curl -X 'POST' \
  'http://localhost:8000/api/v1/ingest/' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@handbook.pdf;type=application/pdf'
```

**Request 2: Chatting with Memory**
```json
// POST http://localhost:8000/api/v1/chat/
{
  "session_id": "user-guid-12345",
  "question": "What is the company policy on remote work?",
  "history": []
}
```

## 3. Example Responses

**Response 1: Document Ingestion**
```json
{
  "status": "success",
  "chunks_processed": 45,
  "message": "Successfully ingested 45 chunks from handbook.pdf."
}
```

**Response 2: Chat Response**
```json
{
  "answer": "The company policy allows for up to 3 days of remote work per week, provided it is approved by your direct manager. Mondays and Fridays are eligible.",
  "sources": [
    {
      "page_content": "Employees may work remotely up to 3 days a week. Approval from direct manager is required...",
      "metadata": {
        "source_file": "handbook.pdf",
        "chunk_id": 12,
        "page_number": 4
      }
    }
  ]
}
```

## 4. How this System Becomes a Global Chatbot Platform

To scale this foundational architecture into a highly available, low-latency global platform, we utilize modern cloud-native principles:

1. **Stateless API & Containerization (Docker)**
   - The FastAPI backend is entirely stateless. We have containerized the app using Docker, meaning it can be replicated infinitely.
   - We deploy these containers across multiple global regions (e.g., AWS us-east, eu-central, ap-southeast).
2. **Kubernetes (K8s) & Global Load Balancing**
   - By orchestrating the Docker containers with Kubernetes, we can spin up new instances dynamically based on CPU/Memory load.
   - A Global Load Balancer (like Cloudflare or AWS Route53) dynamically routes a user in Tokyo to the `ap-southeast` cluster, ensuring massive reduction in network latency.
3. **Decoupled Persistent Storage**
   - **Vector Database**: Instead of single-node local FAISS, the system connects to a managed, globally-distributed Vector DB like **Pinecone** or **Qdrant Cloud**. This ensures all API instances retrieve from the same real-time index.
   - **Session Memory**: SQLite is replaced by **Redis Clusters** with global replication. When a user sends message 1, and message 2 hits a different container, Redis instantly Syncs their session history.
   - **Document Storage**: Uploaded files go straight to Amazon S3 buckets, triggering asynchronous ingestion jobs (AWS SQS + Celery workers) so the API layer never blocks.
4. **Caching & CDN Edge Processing**
   - Semantic caching layers (e.g., Redis Semantic Cache) can intercept common questions (like "What are the pricing tiers?") and instantly return the embedding match without invoking the expensive LLM.
5. **Observability & Analytics**
   - The platform integrates with LangSmith or Datadog to track token usage, generation latency, and user feedback (thumbs up/down). If the LLM starts hallucinating in a specific language or region, Prometheus alerts trigger on-call engineers.
6. **Streaming Data Pipelines**
   - Using FastAPI's streaming response capability coupled with Server-Sent Events (SSE), the LLM's text tokens are streamed back to the frontend instantly across the globe, providing a snappy "ChatGPT-like" typing experience rather than waiting 10 seconds for a full chunk.
