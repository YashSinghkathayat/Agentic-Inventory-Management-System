import os
import logging
from pydantic import BaseModel, Field
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from db import get_product_quantity, update_product_quantity, get_all_products
from vector_store import search_products

logger = logging.getLogger(__name__)

# --- SCHEMAS ---
class ProductInput(BaseModel):
    product_name: str = Field(description="The exact name of the product")

class UpdateInventoryInput(BaseModel):
    product_name: str = Field(description="The exact name of the product")
    quantity: int = Field(description="Quantity to add (positive) or remove (negative)")

class SearchQueryInput(BaseModel):
    query: str = Field(description="The semantic search query based on features")

# --- TOOLS ---

@tool("check_stock", args_schema=ProductInput)
def check_stock(product_name: str) -> str:
    """Check the stock quantity of a given product by name."""
    try:
        qty = get_product_quantity(product_name)
        if qty is not None:
            return f"We have {qty} units of {product_name} in stock."
        return f"Product '{product_name}' not found in inventory."
    except Exception as e:
        logger.error(f"Error in check_stock: {e}")
        return "An internal database error occurred."

@tool("update_inventory", args_schema=UpdateInventoryInput)
def update_inventory(product_name: str, quantity: int) -> str:
    """Update inventory by adding (positive) or reducing (negative) stock."""
    try:
        new_qty = update_product_quantity(product_name, quantity)
        if new_qty is None:
            return f"Product '{product_name}' not found. Cannot update."
        
        return f"Successfully updated {product_name}. New stock level is {new_qty}."
    except ValueError as ve:
        return str(ve)
    except Exception as e:
        logger.error(f"Error in update_inventory: {e}")
        return "An internal error occurred."

@tool("generate_report")
def generate_report() -> str:
    """Generate a comprehensive report of all inventory items."""
    try:
        results = get_all_products()
        if not results:
            return "Inventory is currently empty."
            
        report = "Inventory Report:\n| Product Name | Quantity | Price |\n| --- | --- | --- |\n"
        for name, qty, price in results:
            report += f"| {name} | {qty} | ${price} |\n"
        return report
    except Exception as e:
        logger.error(f"Error in generate_report: {e}")
        return "Failed to generate report."

@tool("search_product_descriptions", args_schema=SearchQueryInput)
def search_product_descriptions(query: str) -> str:
    """Search products based on features or semantic meaning."""
    try:
        results = search_products(query)
        if not results:
            return "No matching products found."
            
        output = "Search Results:\n| Product | Description |\n| --- | --- |\n"
        for r in results:
            output += f"| {r['product']} | {r['description']} |\n"
        return output
    except Exception as e:
        logger.error(f"Error in search: {e}")
        return "Vector search failed."


# --- AGENT SETUP ---
def get_agent_executor():
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    tools = [check_stock, update_inventory, generate_report, search_product_descriptions]
    memory = MemorySaver()
    
    system_prompt = SystemMessage(content="""You are an elite AI Inventory Assistant.
Your core objective: answer user queries about inventory using your tools.

CRITICAL RULES:
1. DO NOT guess product availability or features. Always use tools.
2. If asked for a report or list, ALWAYS present it as a clean Markdown table.
3. Be concise, polite, and professional.""")
    
    return create_react_agent(llm, tools, prompt=system_prompt, checkpointer=memory)

_agent_executor = None

def _get_agent():
    global _agent_executor
    if _agent_executor is None:
        logger.info("Initializing agent executor (first request)...")
        _agent_executor = get_agent_executor()
    return _agent_executor

def run_agent(query: str, thread_id: str = "default_thread") -> str:
    """Execute agent workflow."""
    config = {"configurable": {"thread_id": thread_id}}
    try:
        logger.info(f"Agent thread {thread_id} processing: {query}")
        executor = _get_agent()
        response = executor.invoke({"messages": [("human", query)]}, config)
        return response["messages"][-1].content
    except Exception as e:
        logger.error(f"Agent execution failed: {e}")
        return "I encountered an internal error processing your request."
