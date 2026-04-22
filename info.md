# Project Architecture Overview (AI/ML Engineer Perspective)

## System Overview
The RAG system consists of three tightly‑coupled components designed for scalability and experimental flexibility:

1. **Data Ingestion & Indexing (Python)**
   - Raw documents are chunked (e.g., recursive split) and transformed into dense embeddings using a pre‑trained transformer encoder (e.g., `sentence‑transformers/all‑mpnet‑base‑v2` or OpenAI embeddings).
   - Embeddings are stored in a vector database (FAISS/Chroma) that supports fast approximate‑nearest‑neighbour search and metadata filtering.

2. **FastAPI Retrieval & Generation Service**
   - Exposes a **REST‑ful** JSON API (`/api/chat`, `/api/ingest`, `/api/history`).
   - Handles queries by:
     a) retrieving the top‑k most similar chunks from the vector store,
     b) optionally applying reranking or relevance scoring,
     c) constructing a prompt that concatenates retrieved context with the user query,
     d) sending the prompt to the Large Language Model (e.g., GPT‑3.5‑Turbo, Llama‑2) via the provider SDK.
   - Returns the LLM response along with provenance metadata (source ids, similarity scores).

3. **Next.js Front‑End**
   - A React SPA built with **Tailwind CSS** and **shadcn/ui**, providing a chat‑style interface.
   - Consumes the FastAPI endpoints, displays streaming LLM outputs, and visualises source citations.
   - UI theming is driven by a design system (`globals.css`) that defines color tokens, dark‑mode support, and typographic scales.

---

## Architectural Concepts (AI/ML Focus)
| Concept | AI/ML Relevance |
|---------|-----------------|
| **Separation of Concerns** | Enables independent scaling of the model serving layer (FastAPI) and the UI layer, simplifying experiments with different LLM providers. |
| **Vector Store (FAISS/Chroma)** | Provides efficient similarity search over high‑dimensional embeddings; supports dynamic updates as new documents are ingested. |
| **Embedding Models** | Encapsulate the representation learning step; swapping encoder models only requires changes in the ingestion pipeline. |
| **Prompt Engineering** | The service concatenates retrieved chunks with the user query, forming the context window for the LLM – a key lever for response quality. |
| **RESTful API** | Decouples the LLM inference engine from the client, allowing batch processing, rate‑limiting, and easy integration with monitoring tools. |
| **Tailwind CSS + shadcn/ui** | While UI‑focused, a consistent design system reduces cognitive load for users interpreting model outputs. |
| **Design System / Dark Mode** | Global CSS variables (`--background`, `--foreground`, etc.) enable rapid visual prototyping without touching core model logic. |
| **Dependency Injection (FastAPI)** | Facilitates swapping components such as the embedding provider or vector DB during experimentation. |
| **Docker‑Ready** | Containers ensure reproducible environments for both the inference service and the vector store, critical for reproducible ML research. |

---

## Data Flow Diagram (Textual)
1. **User Query** → Front‑end chat component.
2. **POST /api/chat** → FastAPI receives JSON payload.
3. **Retrieval** → FastAPI queries vector store → returns top‑k chunks with scores.
4. **Prompt Assembly** → Retrieved texts + user query → formatted prompt.
5. **LLM Call** → Prompt sent to chosen LLM provider → generates answer.
6. **Response** → FastAPI returns answer + source metadata.
7. **Render** → Front‑end displays answer, highlights cited sources.

---

## Extensibility for ML Research
- **Swap Embedding Model** – Change the encoder in `utils/embedding.py`; no downstream changes needed.
- **Reranker Integration** – Insert a cross‑encoder step after initial retrieval for higher precision.
- **Hybrid Retrieval** – Combine BM25 keyword search with dense vector similarity.
- **Prompt Templates** – Store multiple prompt variants as Jinja templates and select at runtime.
- **Metric Logging** – Emit retrieval and generation latency, similarity scores, and token usage to a monitoring service.

---

*This documentation aims to give AI/ML engineers a clear mental model of how data moves from raw text through vector search into a generative LLM, and how the surrounding API and UI layers support rapid experimentation.*

## High‑Level Overview
The **RAG (Retrieval‑Augmented Generation) application** is built as a modern full‑stack system that separates concerns into three main layers:

1. **FastAPI Backend** – Handles data retrieval, vector store queries, and LLM inference. It exposes a clean **REST/JSON API** that the frontend consumes. Business logic such as document ingestion, chunking, embedding generation, and result post‑processing lives here.
2. **Next.js Frontend** – A React‑based SPA that provides a premium, responsive UI. It is styled with **Tailwind CSS**, **shadcn/ui** components and follows a dark‑mode ready design system. The frontend communicates with the backend via the API endpoints, displaying chat‑style interactions, search results, and history.
3. **RAG Core (Python)** – Shared utilities for document processing, vector similarity search (e.g., using **FAISS** or **Chroma**), and LLM wrappers. These are imported by the FastAPI service.

The project directory reflects this separation:
```
├─ backend/               # FastAPI service
│   ├─ main.py            # API entry point
│   └─ ...
├─ frontend/              # Next.js UI
│   ├─ src/
│   │   ├─ app/           # Root layout, page.tsx, globals.css
│   │   └─ components/    # UI components (shadcn/ui, custom widgets)
│   └─ ...
├─ README.md
└─ info.md                # <<< This documentation file
```

---

## Architectural Concepts Used

| Concept | Description |
|--------|-------------|
| **Separation of Concerns** | Backend and frontend are independent services, allowing each to be developed, scaled, and deployed separately. |
| **RESTful API** | FastAPI provides clear endpoint contracts (`/api/chat`, `/api/ingest`, etc.) that the React client consumes via `fetch`/`axios`. |
| **RAG Pattern** | Retrieval‑Augmented Generation combines a **vector store** for similarity search with a **large language model** to generate context‑aware responses. |
| **Tailwind CSS + shadcn/ui** | Utility‑first styling enables rapid UI iteration, while shadcn/ui supplies accessible, opinionated component primitives. |
| **Design System / Dark Mode** | Global CSS variables (`--background`, `--foreground`, etc.) defined in `globals.css` provide a cohesive look across light and dark themes. |
| **TypeScript + TSX** | Strong typing in the frontend ensures safe component props and API payloads, reducing runtime errors. |
| **FastAPI Dependency Injection** | Clean separation of services (e.g., embedding provider, vector store) via FastAPI's `Depends` mechanism. |
| **Docker‑Ready** (future) | Both layers can be containerised, enabling deployment to platforms like Render, Fly.io, or Kubernetes while keeping the memory footprint under 512 MiB for the free tier. |

---

## How Data Flows
1. **User Interaction** – The user types a query in the chat UI.
2. **API Call** – The frontend sends a POST request to `POST /api/chat` on the FastAPI backend.
3. **Retrieval** – The backend queries the vector store for the top‑k most similar document chunks.
4. **Augmentation** – Retrieved chunks are concatenated with the user prompt and sent to the LLM.
5. **Response** – The LLM generates a answer which is returned to the frontend.
6. **Render** – The UI displays the answer with smooth animations and optional source citations.

---

## Design System Details (globals.css)
- CSS **custom properties** (`--background`, `--foreground`, etc.) define colors, radii, and fonts.
- Light and dark mode values are scoped under `:root` and `.dark` selectors.
- Tailwind’s `@layer base` injects global resets (`border-border`, `outline-ring/50`) and sets the default `font‑sans`.
- The project uses **OKLCH** color space for perceptually uniform theming.

---

## Extensibility
- **Add new APIs** – Create additional FastAPI routes in `backend/main.py` and expose them via `utils.ts` wrappers.
- **New UI components** – Follow the existing `components/` pattern; use `shadcn/ui` and Tailwind utilities for consistency.
- **Plug‑in vector stores** – Swap the underlying vector DB by implementing the same interface used in the RAG core.

---

*This file serves as a quick reference for developers joining the project, reviewers, or anyone needing a concise snapshot of the architecture.*
