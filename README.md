# Agentic Inventory Management System

A full-stack AI-powered inventory manager using FastAPI, Streamlit, Langchain, and FAISS. 

## Features
- **FastAPI Backend (`main.py`)**: Exposes the `/query` endpoint for the Langchain-powered AI agent.
- **Streamlit Frontend (`app.py`)**: Provides a chat-based user interface for managing and searching inventory.
- **SQLite Database (`db.py`)**: A relational inventory database.
- **Vector FAISS DB (`vector_store.py`)**: Embeds product descriptions using sentence-transformers allowing semantic search (e.g. "show gaming accessories" or "high performance").
- **Langchain Agent (`agent.py`)**: Uses gpt-4o-mini as a central coordinator that automatically invokes available tools (`check_stock`, `update_inventory`, `generate_report`, etc.) depending on user queries. Conversational memory is persisting within threads.

## Architecture

1. **User Input** -> Streamlit Frontend
2. **Streamlit** (HTTP POST /query) -> FastAPI Backend
3. **FastAPI** -> LangChain Agent
4. **Agent Logic** executes tools depending on intent:
   - Needs semantic context? Queries FAISS (`vector_store.py`)
   - Needs direct DB actions? Executes standard queries against SQLite (`db.py`)
5. **Agent** returns natural language formulation back up the chain.

```text
    +-----------+      HTTP POST      +---------+
    | Streamlit | ==================> | FastAPI |
    +-----------+                     +---------+
                                           |
                                           v
       +-------+                      +-------+      +---------+
       | SQLite| <--- (SQL Exec) ---- | Agent | ---> |  FAISS  |     
       +-------+                      +-------+      +---------+
```

## Running the Application

Requires docker and docker-compose. Ensure you provide your `OPENAI_API_KEY` in your `.env` file or export it as an environment variable.

```bash
docker-compose up --build
```
- Frontend UI available at: `http://localhost:8501`
- Backend API available at: `http://localhost:8000`

## Fine-tuning Concept
Read `fine_tune_explanation.md` for our simulated fine-tuning via context prompt-engineering and vector embedding semantic matching.
