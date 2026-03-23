import os
import logging
import threading
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, rely on system env vars

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import run_agent
from db import init_db
from vector_store import init_vector_store

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="Agentic Inventory Management API", description="FastAPI Backend for Langchain Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    thread_id: str = "default_thread"

@app.on_event("startup")
async def startup_event():
    logger.info("Verifying database and vector index status...")
    if not os.path.exists('inventory.db'):
        logger.info("inventory.db not found. Creating SQLite database...")
        init_db()

    if not os.path.exists('faiss_index'):
        logger.info("faiss_index not found. Starting FAISS init in background...")
        thread = threading.Thread(target=init_vector_store, daemon=True)
        thread.start()

@app.post("/query")
async def query_agent(request: QueryRequest):
    try:
        response = run_agent(request.query, thread_id=request.thread_id)
        return {"response": response}
    except Exception as e:
        logger.error(f"Unhandled endpoint error: {e}")
        raise HTTPException(status_code=500, detail="An internal server error occurred.")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
