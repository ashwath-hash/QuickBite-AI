"""Command-line chat loop for QuickBite Phase 1 Order-Status Support Agent."""

from __future__ import annotations

import sys

from agent import QuickBiteAgent

HELP_TEXT = """
Sample questions you can try:
  - My biryani from order 1042 is late, where is it?
  - Who is delivering my order 1045?
  - Where is my food? (missing order ID)
  - Check status for order 9999 (unknown order ID)
  - Tell me a joke (off-topic)
  - Mera order 1044 abhi tak nahi aaya, kahan hai? (Hinglish)
  - Nanna order 1046 elli ide? Delivery partner yaaru? (Kanglish)

Commands:
  help   - Show sample questions and commands
  reset  - Start a new conversation
  exit   - Quit QuickBite Support CLI
""".strip()


def format_tool_trace(tool_calls: list[dict]) -> str:
    """Format tool calls for clean CLI visibility during demos."""
    lines = []
    for call in tool_calls:
        name = call["tool_name"]
        args = ", ".join(f"{k}={v!r}" for k, v in call["input"].items())
        lines.append(f"  [Tool] {name}({args})")
    return "\n".join(lines)


def run_cli() -> None:
    """Start the interactive QuickBite CLI support chat."""
    try:
        agent = QuickBiteAgent()
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        sys.exit(1)

    print("=" * 60)
    print("  QuickBite AI Customer Support (Phase 1: Order Status)")
    print("  Type 'help' for examples, 'reset' for new chat, 'exit' to quit.")
    print("=" * 60)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nQuickBite: Thanks for using QuickBite! Goodbye.")
            break

        if not user_input:
            continue

        lowered = user_input.lower()
        if lowered in {"exit", "quit", "q"}:
            print("QuickBite: Thanks for reaching out to QuickBite! Have a great meal.")
            break
        if lowered == "help":
            print(f"\n{HELP_TEXT}")
            continue
        if lowered in {"reset", "clear"}:
            agent.reset()
            print("QuickBite: Conversation reset! How can I help with your order?")
            continue

        reply, tool_calls = agent.ask(user_input)
        if tool_calls:
            print(format_tool_trace(tool_calls))
        print(f"QuickBite: {reply}")


if __name__ == "__main__":
    run_cli()
