# Phase 3: Strict Fine-Tuning (SFT) Datasets

This directory contains the datasets required for Step 2 of the Phase 3 Execution Guide. The goal of this data is to train the agent to be smarter in core reasoning and factual recall, without modifying the agent's core code.

## File Structure

- **`logic_reasoning.jsonl`**: Focuses on pure logic, deduction, ordering, and spatial/temporal reasoning.
- **`knowledge_search.jsonl`**: Focuses on factual, verifiable, single-answer questions.

## Dataset Rules (Strict)

- **Format**: JSONL (JSON Lines). Each line must be a valid JSON object.
- **Schema**: `{"prompt": "...", "ideal_answer": "..."}`
- **No Tools**: The agent must answer these using its internal weights. Do not include tool calls or tool-use syntax in the `ideal_answer`.
- **No JSON Wrappers**: The `ideal_answer` must be plain text. Do not output a JSON object in the answer string.
- **No Meta-commentary**: The answers should be direct and clear without conversational filler (e.g., "Here is the answer you requested...").

## Scaling Up

The current files contain an initial batch of 10 high-quality examples each. To complete Phase 3, scale these datasets up to **150-300 examples per file** before running the fine-tuning job on your local LLM.