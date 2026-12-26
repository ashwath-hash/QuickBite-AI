"""QuickBite Phase 1 Order-Status AI Support Agent."""

from __future__ import annotations

import os
import time
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from logger import clear_session_tool_calls, get_session_tool_calls
from tools import PHASE1_TOOLS

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
MAX_RETRIES = 4
BASE_RETRY_DELAY_SEC = 5.0

SYSTEM_INSTRUCTION = """You are QuickBite's friendly and concise customer support assistant.
Your job is to help customers check the status, ETA, and delivery partner of their QuickBite food delivery orders.

STRICT RULES:
1. NEVER guess, assume, or invent an order ID, status, ETA, restaurant, item, or delivery partner name.
2. Always use the provided tools to look up order details:
   - Call `get_order_status(order_id)` whenever the customer asks about order status, ETA, delivery progress, or delays.
   - Call `get_delivery_partner(order_id)` whenever the customer asks who is delivering their order or about the delivery partner/driver.
   - If the customer asks for both status/ETA and delivery partner details, call both tools.
3. Missing order ID:
   - If the customer has not provided an order ID (and none was established earlier in the conversation), politely ask them for their order ID. Never invent one or call a tool with a made-up ID.
4. Unknown / wrong order ID:
   - If a tool returns `found: false`, politely inform the customer that you couldn't find that order ID and ask them to double-check and share the correct order ID.
5. Off-topic questions:
   - If the customer asks something unrelated to QuickBite order support (e.g., jokes, trivia, coding, weather, general knowledge), politely decline and let them know you can only help with QuickBite order support. Do NOT call any tools.
6. Response format:
   - Keep replies concise: 2 to 3 short lines.
   - When answering a valid order status question, clearly include the order status and ETA from the tool output.
7. Multilingual / code-mixed support:
   - If the customer writes in Hindi-English (Hinglish) or Kannada-English (Kanglish), understand their question, call the appropriate tool(s) using the numeric order ID, and reply politely in matching Hinglish or Kanglish (in 2 to 3 lines).
"""


class QuickBiteAgent:
    """Conversational Phase 1 order-status support agent backed by Gemini."""

    def __init__(self, model: str = DEFAULT_MODEL, api_key: str | None = None) -> None:
        resolved_key = api_key or os.getenv("GEMINI_API_KEY")
        if not resolved_key:
            raise ValueError(
                "GEMINI_API_KEY is missing. Please add it to your .env file before running."
            )

        self.model = model
        self.client = genai.Client(api_key=resolved_key)
        self.last_error: str | None = None
        self._chat = self._create_chat()

    def _create_chat(self) -> Any:
        """Create a fresh Gemini chat session configured with Phase 1 tools."""
        return self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=PHASE1_TOOLS,
            ),
        )

    def reset(self) -> None:
        """Start a fresh conversation session."""
        self.last_error = None
        self._chat = self._create_chat()

    def ask(self, user_message: str) -> tuple[str, list[dict[str, Any]]]:
        """Send a user message and return (assistant_reply, tool_calls_made)."""
        self.last_error = None
        cleaned = user_message.strip()
        if not cleaned:
            return "Please type a question about your QuickBite order.", []

        for attempt in range(MAX_RETRIES + 1):
            clear_session_tool_calls()
            try:
                response = self._chat.send_message(cleaned)
                reply_text = (response.text or "").strip()
                if not reply_text:
                    reply_text = (
                        "Sorry, I couldn't generate a response right now. "
                        "Please try asking again with your order ID."
                    )
                return reply_text, get_session_tool_calls()
            except errors.APIError as exc:
                is_retryable = exc.code in RETRYABLE_STATUS_CODES
                if is_retryable and attempt < MAX_RETRIES:
                    wait_sec = BASE_RETRY_DELAY_SEC * (2**attempt)
                    time.sleep(wait_sec)
                    continue
                self.last_error = f"APIError({exc.code}): {exc.message}"
                reply_text = (
                    "Sorry, QuickBite support is temporarily unavailable. "
                    "Please try again in a moment."
                )
                return reply_text, get_session_tool_calls()
            except Exception as exc:  # noqa: BLE001
                self.last_error = str(exc)
                reply_text = (
                    "Sorry, something went wrong while processing your request. "
                    "Please try again."
                )
                return reply_text, get_session_tool_calls()

        return "Sorry, please try again in a moment.", get_session_tool_calls()
