# Fine-Tuning Explanation for Text-to-SQL

This document explains the conceptual approach for fine-tuning a Large Language Model (LLM) for specific Natural Language to SQL (text-to-SQL) capabilities, focusing on the techniques that allow for efficient adaptations like LoRA and QLoRA.

## 1. LoRA (Low-Rank Adaptation)
LoRA is an efficient fine-tuning technique that drastically reduces the number of trainable parameters. Instead of updating all the weights of a massive pre-trained model (full fine-tuning), LoRA injects trainable low-rank decomposition matrices into the model's layers (specifically the attention blocks). This allows the model to learn new behaviors (like generating SQL queries from text) while keeping the original model weights frozen.
- **Benefits:** Faster training, significantly lower memory footprint, and comparable performance to full fine-tuning.

## 2. QLoRA (Quantized LoRA)
QLoRA takes LoRA a step further by quantizing the base model weights to 4-bit precision. This further reduces the VRAM requirements during training, making it possible to fine-tune large models (like LLaMA-3 8B) on a single consumer-grade GPU.
- **Process:** The frozen base model is stored in 4-bit, but the LoRA adapters are kept in 16-bit float. Backpropagation happens through the quantized weights to update the LoRA adapters.

## 3. Dataset Example (Text-to-SQL)
To train an LLM on Text-to-SQL for our inventory tracking system, the dataset focuses on translating natural language into valid SQLite queries specific to our schema (`inventory(id, name, quantity, description)`).

**Format:**
```json
[
  {
    "instruction": "Convert the following natural language query into a SQL standard query for the table: inventory(id, name, quantity, description).",
    "input": "How many laptops do we have in stock?",
    "output": "SELECT quantity FROM inventory WHERE name = 'Laptop';"
  },
  {
    "instruction": "Convert the following natural language query into a SQL standard query for the table: inventory(id, name, quantity, description).",
    "input": "Update the stock for Mouse by adding 20 units.",
    "output": "UPDATE inventory SET quantity = quantity + 20 WHERE name = 'Mouse';"
  },
  {
    "instruction": "Convert the following natural language query into a SQL standard query for the table: inventory(id, name, quantity, description).",
    "input": "List all products and their quantities.",
    "output": "SELECT name, quantity FROM inventory;"
  }
]
```

## 4. Sample Training Logs (Fake)
During QLoRA fine-tuning, the logs typically show epochs, training loss, and learning rate. The loss should decrease over time as the model adapts to the SQL generation format.

```
[INFO] Loading LLaMA-3-8b-Instruct in 4-bit...
[INFO] Injecting LoRA adapters (r=16, alpha=32, target_modules=['q_proj', 'v_proj'])
[INFO] Trainable params: 4,194,304 || All params: 8,004,194,304 || Trainable%: 0.0524%
[INFO] Starting training...

Epoch 1/3 | Step 50/300     | Loss: 2.1405 | LR: 1.00e-5
Epoch 1/3 | Step 100/300    | Loss: 1.8432 | LR: 3.00e-5
Epoch 2/3 | Step 150/300    | Loss: 1.2056 | LR: 5.00e-5
Epoch 2/3 | Step 200/300    | Loss: 0.9821 | LR: 4.50e-5
Epoch 3/3 | Step 250/300    | Loss: 0.7643 | LR: 2.00e-5
Epoch 3/3 | Step 300/300    | Loss: 0.6120 | LR: 0.00e-5

[INFO] Training complete. Saving LoRA weights to './results/lora-sql-inventory'.
```
