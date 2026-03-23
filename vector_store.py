import os
import sqlite3
import logging
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

FAISS_DB_PATH = os.path.join(os.path.dirname(__file__), 'faiss_index')
SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), 'inventory.db')

def get_embeddings_model():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def init_vector_store():
    logger.info("Initializing Vector Store from SQLite database...")
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name, description FROM products")
        rows = cursor.fetchall()
        conn.close()
    except sqlite3.OperationalError as e:
        logger.error(f"Database error during FAISS init: {e}. Please ensure DB is initialized.")
        return None

    documents = []
    for name, description in rows:
        if description:
            doc = Document(
                page_content=description,
                metadata={"product_name": name}
            )
            documents.append(doc)
    
    if not documents:
        logger.warning("No documents found in inventory to index.")
        return None

    try:
        embeddings = get_embeddings_model()
        vectorstore = FAISS.from_documents(documents, embeddings)
        vectorstore.save_local(FAISS_DB_PATH)
        logger.info("Vector store initialized and FAISS index saved locally.")
        return vectorstore
    except Exception as e:
        logger.error(f"Failed to create or save vector store: {e}")
        return None

def get_vector_store():
    try:
        if os.path.exists(FAISS_DB_PATH):
            embeddings = get_embeddings_model()
            return FAISS.load_local(FAISS_DB_PATH, embeddings, allow_dangerous_deserialization=True)
        return init_vector_store()
    except Exception as e:
        logger.error(f"Error loading vector store: {e}")
        return None

def add_product_to_vector_store(name: str, description: str):
    """Dynamically add or update a product in the FAISS index."""
    try:
        vs = get_vector_store()
        if vs is not None and description:
            doc = Document(page_content=description, metadata={"product_name": name})
            vs.add_documents([doc])
            vs.save_local(FAISS_DB_PATH)
            logger.info(f"Successfully added '{name}' to vector store.")
    except Exception as e:
        logger.error(f"Failed to dynamically update vector store: {e}")

def search_products(query: str, k: int = 2):
    """Search for products based on semantic query"""
    try:
        vs = get_vector_store()
        if vs is None:
            return []
        results = vs.similarity_search(query, k=k)
        return [{"product": doc.metadata["product_name"], "description": doc.page_content} for doc in results]
    except Exception as e:
        logger.error(f"Vector search failed for query '{query}': {e}")
        return []

if __name__ == "__main__":
    init_vector_store()
