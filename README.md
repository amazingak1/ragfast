# Document RAG Chat

A modern, interactive Document RAG (Retrieval-Augmented Generation) Chat application built with a **FastAPI** backend and a **Next.js** frontend. This app allows you to upload documents (PDF, DOCX, TXT) and chat with them using Google's Gemini API with a fallback to Groq.

## Features

- **Interactive UI**: A premium, animated chat interface featuring `framer-motion` and a dynamic "Falling Pattern" background.
- **RAG Pipeline**: Built with LangChain and FAISS for efficient document indexing and retrieval.
- **Dual LLM Support**: Uses Gemini 2.5 Flash as the primary model and Mixtral-8x7b on Groq as a fallback.
- **Streaming Responses**: Real-time streaming of AI responses using Server-Sent Events (SSE).
- **FastAPI Backend**: Robust API for document processing and chat interactions.
- **Next.js Frontend**: Modern React framework with Tailwind CSS and shadcn/ui components.

## Project Structure

```text
.
├── frontend/           # Next.js React frontend
│   ├── src/
│   │   ├── app/        # Application routes and global styles
│   │   ├── components/ # React components (AnimatedAIChat, FallingPattern)
│   │   └── lib/        # Utility functions (cn)
│   └── ...
├── backend/            # FastAPI backend server
│   ├── main.py         # FastAPI App
│   └── requirements.txt
├── .env                # Environment variables (API Keys)
└── ...
```

## Setup and Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm (or yarn/pnpm)
- API Keys for Google AI Studio (Gemini) and Groq.

### 1. Backend Setup

1. **Navigate to Backend Directory**:
   ```bash
   cd backend
   ```

2. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   Create a `.env` file in the root directory:
   ```env
   GOOGLE_API_KEY=your_gemini_api_key
   GROQ_API_KEY=your_groq_api_key
   ```

5. **Run the FastAPI Server**:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

### 2. Frontend Setup

1. **Navigate to the Frontend Directory**:
   ```bash
   cd ../frontend
   ```

2. **Install Dependencies**:
   ```bash
   npm install
   ```

3. **Run the Development Server**:
   ```bash
   npm run dev
   ```

4. **Access the Application**:
   Open [http://localhost:3000](http://localhost:3000) in your browser.

## Tech Stack

- **Backend**: FastAPI, LangChain, FAISS, Google GenAI SDK, Groq SDK.
- **Frontend**: Next.js 15+, React, Tailwind CSS v4, Framer Motion, Lucide React, shadcn/ui.
