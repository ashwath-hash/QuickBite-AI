# QuickBite AI Customer Support Agent — Phase 1

An AI customer support agent for **QuickBite** (a fictional food delivery app) built in Python with the official Google GenAI SDK (`google-genai`).

In **Phase 1 (Week 1)**, the agent answers customer questions like *"Where is my order?"* by extracting the order ID, calling Python tools against mock order data, logging tool calls, and replying concisely in 2–3 lines — instructed not to guess or invent order details.

---

## Features Implemented (Phase 1)

- **Synthetic Mock Order Dataset (`data/orders.json`)**: 30 synthetic mock food delivery orders (`1041`–`1070`) created with AI assistance (no real customer data). Covers `Order Confirmed`, `Preparing`, `Picked up`, `Out for delivery`, `Delayed`, `Delivered`, and `Cancelled` statuses, ETAs, items, amounts, and delivery partners (including unassigned orders).
- **Order Lookup Tools (`tools.py`)**:
  - `get_order_status(order_id)` — returns status, ETA, restaurant, items, customer, and amount (or a structured not-found/error message).
  - `get_delivery_partner(order_id)` — returns assigned delivery partner details (or handles unassigned, cancelled, or unknown orders).
- **Structured Tool-Call Logging (`logger.py` → `logs/tool_calls.log`)**: Records tool calls in JSON Lines format with UTC `timestamp`, `tool_name`, `input`, and `output` (best-effort file write; disk write errors print a warning instead of crashing the chat).
- **Conversational Agent (`agent.py`)**:
  - Uses Gemini (`gemini-3.5-flash-lite`) automatic function calling with grounding instructions.
  - Handles valid order IDs, missing order IDs (asks politely without inventing one), unknown order IDs (reports not found and asks again), and off-topic queries (stays on QuickBite support).
  - Retries transient API rate limits (`429`) and server errors (`500`/`502`/`503`/`504`) with exponential backoff, while showing customers generic, friendly error messages rather than internal exception details.
- **Stretch Goal — Multilingual / Code-Mixed Support**: Handles **Hindi-English (Hinglish)** and **Kannada-English (Kanglish)** queries while invoking the same order tools.
- **Interactive CLI (`main.py`)**: Multi-turn command-line chat loop with live `[Tool]` call display and `help`, `reset`, and `exit` commands.
- **End-to-End Test Suite (`run_tests.py`)**: Validates the 30-order dataset, runs 10 test questions (normal, edge, failure, Hinglish, Kanglish), verifies exact expected tool calls and order IDs, and writes a Markdown report to `outputs/phase1_test_results.md`.

---

## Phase 1 Test Results (10/10 Passed)

The recorded Phase 1 run in `outputs/phase1_test_results.md` (with corresponding tool logs in `logs/tool_calls.log`) passed **10/10** scenarios:

| # | Category | Scenario | Expected Tools | Actual Tools | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | Normal | Valid order status & ETA (`1042`) | `get_order_status` | `get_order_status` | **PASS** |
| 2 | Normal | Delivery partner lookup (`1045`) | `get_delivery_partner` | `get_delivery_partner` | **PASS** |
| 3 | Normal | Combined status, ETA, and delivery partner (`1048`) | `get_order_status`, `get_delivery_partner` | `get_order_status`, `get_delivery_partner` | **PASS** |
| 4 | Normal | Already delivered order check (`1050`) | `get_order_status` | `get_order_status` | **PASS** |
| 5 | Edge | Preparing order with no delivery partner yet (`1043`) | `get_delivery_partner` | `get_delivery_partner` | **PASS** |
| 6 | Edge | Missing order ID (asks politely, no tool call) | None | None | **PASS** |
| 7 | Failure | Unknown / wrong order ID (`9999`) | `get_order_status` | `get_order_status` | **PASS** |
| 8 | Failure | Off-topic question (`Tell me a joke!`) | None | None | **PASS** |
| 9 | Stretch (Hinglish) | Hindi-English order delay & ETA query (`1044`) | `get_order_status` | `get_order_status` | **PASS** |
| 10 | Stretch (Kanglish) | Kannada-English status & delivery partner query (`1046`) | `get_order_status`, `get_delivery_partner` | `get_order_status`, `get_delivery_partner` | **PASS** |

> **Verification scope:** Automated checks in `run_tests.py` verify dataset validity, exact tool selection (rejecting missing or unexpected tool calls), and passed `order_id` values. Final natural-language reply accuracy, conciseness, tone, and Hinglish/Kanglish phrasing were **manually reviewed** in `outputs/phase1_test_results.md`.

---

## Project Structure

```text
OuickBite-AI/
├── data/
│   └── orders.json                 # 30 synthetic mock food delivery orders
├── logs/
│   └── tool_calls.log              # JSONL log of tool invocations
├── outputs/
│   └── phase1_test_results.md      # Recorded 10 end-to-end test questions & outputs
├── agent.py                        # QuickBiteAgent class (Gemini chat + system prompt + retries)
├── logger.py                       # Tool-call logger (disk JSONL + per-turn trace)
├── main.py                         # Interactive CLI chat loop
├── run_tests.py                    # 10-question Phase 1 test runner
├── tools.py                        # get_order_status() and get_delivery_partner()
├── .env.example                    # Placeholder template for environment variables
├── .gitignore                      # Ignores venv/, .env, __pycache__/, *.pyc, assignment doc
└── requirements.txt                # Python dependencies
```

---

## Setup & Usage

### 1. Prerequisites
- Python 3.10+
- A free Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### 2. Install Dependencies
```bash
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and add your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```
*(Never commit `.env` to GitHub — it is listed in `.gitignore`.)*

### 4. Run the Interactive CLI Chat
```bash
python main.py
```
Example session:
```text
You: My biryani from order 1042 is late, where is it?
  [Tool] get_order_status(order_id=1042)
QuickBite: Your order from Spice Kitchen is currently out for delivery!
The estimated time of arrival (ETA) is in 15 minutes.
```

### 5. Run the 10 End-to-End Tests
```bash
# Append new tool calls to logs/tool_calls.log
python run_tests.py

# Start with a clean log file (WARNING: deletes existing logs/tool_calls.log)
python run_tests.py --fresh-log
```
This validates `data/orders.json`, runs all 10 scenarios with a pause between requests (`--delay`, default 3s), logs tool calls to `logs/tool_calls.log`, and writes the report to `outputs/phase1_test_results.md`. Note that `--fresh-log` permanently deletes the previous `logs/tool_calls.log` before running.

---

## Design Choices & Framework Justification

1. **Why plain Python + `google-genai` (instead of LangChain / LangGraph / CrewAI)?**
   - Phase 1 is a single tool-calling agent with 2 straightforward lookup tools. Using the official `google-genai` SDK directly keeps the implementation minimal, readable, easy to debug, and easy to explain line-by-line during code reviews.
   - Separating `data/`, `tools.py`, `logger.py`, `agent.py`, and `main.py` keeps the project ready to extend in Phase 2 (refund policy RAG) and Phase 3 (multi-agent review, guardrails, UI).
2. **Why `gemini-3.5-flash-lite`?**
   - Available on Gemini's free tier, fast, supports native Python function calling, and handles code-mixed Hinglish and Kanglish queries well.
3. **Tool-Call Logging (`logger.py` → `logs/tool_calls.log`)**
   - Calling `log_tool_call()` inside each tool function records tool invocations with timestamp, tool name, input, and output in a consistent JSONL format. Disk write failures are caught and reported as warnings so the chat loop does not crash.
4. **Concrete Type Annotations in `tools.py`**
   - `tools.py` avoids `from __future__ import annotations` so `google-genai` automatic function calling inspects real Python runtime types (`int`, `dict`) rather than deferred strings.

---

## Known Limits (Phase 1 Scope)

- **Synthetic mock JSON storage**: Orders come from a static local `data/orders.json` file rather than a live database.
- **Prompt-guided LLM behavior**: Grounding, response length (2–3 lines), and off-topic refusals rely on system instructions rather than deterministic guarantees; automated tests verify tool calls and order IDs, while reply content is manually reviewed.
- **Best-effort file logging**: If disk writes fail (e.g., permission or I/O errors), `logger.py` prints a warning and continues without aborting the response.
- **No refund or complaint policy lookup yet**: Refund calculation, RAG policy lookup, and human escalation are scoped for **Phase 2**.
- **No PII masking or prompt-injection guardrails yet**: Log redaction, prompt-injection defense, multi-agent review, and a web UI are scoped for **Phase 3**.
- **Free-tier API rate limits**: Rapid consecutive requests can hit Gemini free-tier RPM limits; `agent.py` retries transient errors with exponential backoff, and `run_tests.py` pauses between test cases (`--delay`).

---

## AI Assistance & Attribution

- **ChatGPT** and **Antigravity** were used as AI coding assistants during Phase 1 development (including generating the 30 synthetic mock orders in `data/orders.json`, drafting code/tests, and reviewing documentation).
- All code and test outputs were reviewed to ensure every line can be understood and explained during the Phase 1 demo.
