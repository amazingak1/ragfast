import os
import tempfile
import time
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# LangChain
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader
)
from langchain_google_genai import GoogleGenerativeAIEmbeddings
# Gemini SDK
from google import genai
from groq import Groq

# ---------------- ENV ----------------
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

google_client = genai.Client(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

app = FastAPI()

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for state (for demo purposes)
import logging
logger = logging.getLogger("uvicorn.error")

if GOOGLE_API_KEY:
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=GOOGLE_API_KEY)
else:
    logger.warning("GOOGLE_API_KEY not found. Embeddings will fail if used.")
    embeddings = None

vectorstore = None
chat_history = []

def build_vectorstore(file_path: str, file_ext: str):
    file_ext = file_ext.lower().lstrip(".")
    if file_ext == "pdf":
        loader = PyPDFLoader(file_path)
    elif file_ext == "docx":
        loader = Docx2txtLoader(file_path)
    elif file_ext == "txt":
        loader = TextLoader(file_path, encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {file_ext}")

    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    chunks = splitter.split_documents(documents)
    return FAISS.from_documents(chunks, embeddings)

@app.get("/")
async def root():
    return {"status": "online"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    global vectorstore
    file_ext = os.path.splitext(file.filename)[1]
    
    if not file_ext:
        raise HTTPException(status_code=400, detail="Could not detect file extension.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
        tmp.write(await file.read())
        file_path = tmp.name

    try:
        vectorstore = build_vectorstore(file_path, file_ext)
        return {"message": "Document indexed successfully!", "filename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {e}")

class ChatRequest(BaseModel):
    query: str

@app.post("/chat")
async def chat(request: ChatRequest):
    global vectorstore, chat_history
    query = request.query
    
    if not vectorstore:
        raise HTTPException(status_code=400, detail="Please upload a document first.")
        
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    docs = retriever.invoke(query)
    context = "\n\n".join(doc.page_content for doc in docs)

    # Format chat history (last 5 turns to keep context window manageable)
    history_text = ""
    if chat_history:
        history_text = "Previous Conversation:\n"
        for turn in chat_history[-5:]:
            history_text += f"User: {turn['user']}\nAssistant: {turn['assistant']}\n"

    prompt = f"""
    Answer ONLY using the context below.
    If the answer is not present, say "I don't know (based on the provided document)".
    Answer briefly.

    Context:
    {context}
    
    {history_text}

    Current Question:
    {query}
    """
    
    full_response = ""
    sources = [{"source": os.path.basename(doc.metadata.get("source", "Document")), "page": doc.metadata.get("page", "N/A"), "content": doc.page_content} for doc in docs]

    try:
        if google_client:
            response = google_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            full_response = response.text
        else:
            raise Exception("Google API key not available")
    except Exception as e:
        if not groq_client:
            raise HTTPException(status_code=500, detail="Gemini failed and Groq API key not found.")
            
        message = groq_client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[{"role": "user", "content": prompt}],
        )
        full_response = message.choices[0].message.content

    chat_history.append({"user": query, "assistant": full_response})
    
    return {"response": full_response, "sources": sources}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
