# Fine-Tuning Simulation Explained

While true fine-tuning requires significant computational power, large datasets, and rigorous training algorithms (like LoRA via backpropagation), this project implements a **Fine-Tuning Simulation**.

We achieve "fine-tuned-like" behavior without touching the model weights. The combination of techniques ensures the model executes highly specific internal logic, avoiding hallucinations while retrieving custom data accurately.

## 1. Context Engineering (Prompting Strategy)
The system prompt in `agent.py` acts as a zero/few-shot mechanism for standard operational flow.
Instead of training the model on thousands of dialogues to teach it *how* to use the tools, we explicitly mandate the JSON-calling structures alongside its reasoning instructions.
```python
system_prompt = SystemMessage(content="""You are a Senior AI Inventory Management Assistant.
Your core objective is to accurately manage and query inventory operations.
You MUST rely on your provided tools to answer user questions containing factual inventory state. 
Do not guess product availability or quantities without using a tool.
...""")
```
This forces the out-of-the-box model to specialize on "inventory-assistant mode", simulating fine-tuned behavioral modifications.

## 2. Retrieval-Augmented Generation (RAG) using FAISS
Fine-tuning is often mistakenly believed to be the only way to "teach" an LLM new facts (e.g. specifically an organization's obscure product catalogs).
In reality, parameterizing new knowledge directly into model weights is inefficient and prone to catastrophic forgetting. 

We simulated the ultimate fine-tuning data-absorption by embedding product data (`inventory.db`) with HuggingFace sentence transformers, which are stored in the memory vector database cache `faiss_index`. When the agent receives an abstract query ("mechanical device"), it queries FAISS instead of its own hallucinated parametric memory. Look at `search_product_descriptions(query)` in `agent.py`.

By pairing Prompt Engineering with RAG, we achieve an effect robust enough that it simulates an LLM explicitly fine-tuned for inventory retrieval and semantic categorization logic.
