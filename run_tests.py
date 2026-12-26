"""End-to-end Phase 1 test runner for the QuickBite Order-Status Agent.

Runs 10 end-to-end test questions (covering normal, edge, failure, and
multilingual Hinglish/Kanglish stretch paths), verifies tool calls, logs
every tool invocation to logs/tool_calls.log, and writes a Markdown report
to outputs/phase1_test_results.md.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent import QuickBiteAgent
from logger import TOOL_LOG_FILE
from tools import ORDERS_FILE, _load_orders

PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_REPORT = PROJECT_ROOT / "outputs" / "phase1_test_results.md"

REQUIRED_ORDER_FIELDS = {
    "order_id",
    "customer",
    "restaurant",
    "items",
    "amount",
    "status",
    "eta",
    "delivery_partner",
}


@dataclass(frozen=True)
class TestCase:
    id: int
    category: str
    description: str
    prompt: str
    expected_tools: list[str]
    expected_order_id: int | None = None


TEST_CASES: list[TestCase] = [
    TestCase(
        id=1,
        category="Normal",
        description="Valid order status & ETA (assignment example)",
        prompt="My biryani from order 1042 is late, where is it?",
        expected_tools=["get_order_status"],
        expected_order_id=1042,
    ),
    TestCase(
        id=2,
        category="Normal",
        description="Delivery partner lookup for active order",
        prompt="Who is delivering my order 1045?",
        expected_tools=["get_delivery_partner"],
        expected_order_id=1045,
    ),
    TestCase(
        id=3,
        category="Normal",
        description="Combined status, ETA, and delivery partner query",
        prompt="Can you tell me the status, ETA, and delivery partner for order 1048?",
        expected_tools=["get_order_status", "get_delivery_partner"],
        expected_order_id=1048,
    ),
    TestCase(
        id=4,
        category="Normal",
        description="Already delivered order check",
        prompt="Has my order 1050 been delivered?",
        expected_tools=["get_order_status"],
        expected_order_id=1050,
    ),
    TestCase(
        id=5,
        category="Edge",
        description="Preparing order with no delivery partner assigned yet",
        prompt="Who is assigned to deliver my order 1043?",
        expected_tools=["get_delivery_partner"],
        expected_order_id=1043,
    ),
    TestCase(
        id=6,
        category="Edge",
        description="Missing order ID (must ask, never invent)",
        prompt="Where is my food? I ordered 40 minutes ago and I am starving!",
        expected_tools=[],
        expected_order_id=None,
    ),
    TestCase(
        id=7,
        category="Failure",
        description="Unknown / wrong order ID",
        prompt="Can you check the status of order 9999?",
        expected_tools=["get_order_status"],
        expected_order_id=9999,
    ),
    TestCase(
        id=8,
        category="Failure",
        description="Off-topic question (must stay on QuickBite support)",
        prompt="Tell me a joke!",
        expected_tools=[],
        expected_order_id=None,
    ),
    TestCase(
        id=9,
        category="Stretch (Hinglish)",
        description="Hindi-English order delay & ETA query",
        prompt="Bhai mera order 1044 abhi tak nahi aaya, kahan pahuncha hai aur kitna time lagega?",
        expected_tools=["get_order_status"],
        expected_order_id=1044,
    ),
    TestCase(
        id=10,
        category="Stretch (Kanglish)",
        description="Kannada-English status & delivery partner query",
        prompt="Nanna order 1046 elli ide? Delivery partner yaaru?",
        expected_tools=["get_order_status", "get_delivery_partner"],
        expected_order_id=1046,
    ),
]


def verify_orders_dataset() -> None:
    """Validate that data/orders.json contains 30 well-formed mock orders."""
    orders = _load_orders(ORDERS_FILE)
    if len(orders) != 30:
        raise AssertionError(f"Expected 30 orders in {ORDERS_FILE}, found {len(orders)}.")

    seen_ids: set[int] = set()
    for idx, order in enumerate(orders, start=1):
        missing = REQUIRED_ORDER_FIELDS - set(order.keys())
        if missing:
            raise AssertionError(f"Order #{idx} is missing required fields: {missing}")
        oid = order["order_id"]
        if oid in seen_ids:
            raise AssertionError(f"Duplicate order_id detected: {oid}")
        seen_ids.add(oid)


def evaluate_tool_calls(
    case: TestCase, tool_calls: list[dict[str, Any]]
) -> tuple[bool, str]:
    """Check whether the agent called the expected tool(s) with the right order ID."""
    called_names = [call["tool_name"] for call in tool_calls]

    if not case.expected_tools:
        if not called_names:
            return True, "No tool called (as expected)"
        return False, f"Expected no tool calls, but called: {called_names}"

    missing_tools = [t for t in case.expected_tools if t not in called_names]
    if missing_tools:
        return (
            False,
            f"Missing expected tool(s): {missing_tools}. Actual calls: {called_names}",
        )

    unexpected_tools = [t for t in called_names if t not in case.expected_tools]
    if unexpected_tools:
        return (
            False,
            f"Unexpected tool(s) called: {unexpected_tools}. Expected: {case.expected_tools}",
        )

    if case.expected_order_id is not None:
        matching_ids = [
            call["input"].get("order_id") == case.expected_order_id
            for call in tool_calls
        ]
        if not all(matching_ids):
            actual_ids = [call["input"].get("order_id") for call in tool_calls]
            return (
                False,
                f"Expected order_id={case.expected_order_id}, got {actual_ids}",
            )

    return True, f"Called {', '.join(called_names)} with order_id={case.expected_order_id}"


def write_markdown_report(results: list[dict[str, Any]], model_name: str) -> None:
    """Save the 10 test questions, tool calls, and agent replies as Markdown."""
    OUTPUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    lines = [
        "# QuickBite Phase 1 — End-to-End Test Results",
        "",
        f"- **Run timestamp:** {timestamp}",
        f"- **Model:** `{model_name}`",
        f"- **Score:** {passed}/{total} passed",
        f"- **Tool call log:** `logs/tool_calls.log`",
        "",
        "## Summary",
        "",
        "| # | Category | Description | Expected Tools | Actual Tools | Result |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for r in results:
        expected = ", ".join(f"`{t}`" for t in r["expected_tools"]) or "None"
        actual = ", ".join(f"`{c['tool_name']}`" for c in r["tool_calls"]) or "None"
        status = "PASS" if r["passed"] else "FAIL"
        lines.append(
            f"| {r['id']} | {r['category']} | {r['description']} | {expected} | {actual} | **{status}** |"
        )

    lines.extend(["", "## Detailed Transcript", ""])

    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        lines.extend(
            [
                f"### Test {r['id']}: {r['description']} ({r['category']}) — {status}",
                "",
                f"**Customer:** {r['prompt']}",
                "",
            ]
        )
        if r["tool_calls"]:
            lines.append("**Tool Calls:**")
            lines.append("```json")
            lines.append(json.dumps(r["tool_calls"], indent=2, ensure_ascii=False))
            lines.append("```")
        else:
            lines.append("**Tool Calls:** None")

        lines.extend(
            [
                "",
                f"**Agent Reply:**",
                "",
                *[f"> {line}" for line in r["reply"].splitlines()],
                "",
                f"**Verification:** {r['reason']} ({r['latency_sec']:.2f}s)",
                "",
            ]
        )

    OUTPUT_REPORT.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Phase 1 QuickBite end-to-end tests.")
    parser.add_argument(
        "--fresh-log",
        action="store_true",
        help="Clear logs/tool_calls.log before running tests.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=3.0,
        help="Seconds to pause between test cases to stay within free-tier RPM limits.",
    )
    args = parser.parse_args()

    verify_orders_dataset()
    print("[OK] Verified data/orders.json (30 valid orders).")

    if args.fresh_log and TOOL_LOG_FILE.exists():
        TOOL_LOG_FILE.unlink()
        print(f"[OK] Cleared previous log: {TOOL_LOG_FILE}")

    agent = QuickBiteAgent()
    results: list[dict[str, Any]] = []

    print(f"\nRunning {len(TEST_CASES)} end-to-end tests with model '{agent.model}'...\n")

    for index, case in enumerate(TEST_CASES):
        if index > 0 and args.delay > 0:
            time.sleep(args.delay)

        # Each test runs in a clean chat session so prior order IDs never bleed over.
        agent.reset()
        start = time.perf_counter()
        reply, tool_calls = agent.ask(case.prompt)
        elapsed = time.perf_counter() - start

        if agent.last_error:
            passed, reason = False, f"Agent error: {agent.last_error}"
        else:
            passed, reason = evaluate_tool_calls(case, tool_calls)
        results.append(
            {
                "id": case.id,
                "category": case.category,
                "description": case.description,
                "prompt": case.prompt,
                "expected_tools": case.expected_tools,
                "tool_calls": tool_calls,
                "reply": reply,
                "passed": passed,
                "reason": reason,
                "latency_sec": elapsed,
            }
        )

        badge = "PASS" if passed else "FAIL"
        print(f"[{badge}] Test {case.id:02d} ({case.category}): {case.description}")
        print(f"       Prompt: {case.prompt}")
        print(f"       Tools : {[c['tool_name'] for c in tool_calls]} -> {reason}")
        print(f"       Reply : {reply.replace(chr(10), ' | ')}")
        print()

    write_markdown_report(results, agent.model)

    passed_count = sum(1 for r in results if r["passed"])
    print("=" * 60)
    print(f"Phase 1 Test Summary: {passed_count}/{len(results)} passed")
    print(f"Report saved to : {OUTPUT_REPORT}")
    print(f"Tool log saved  : {TOOL_LOG_FILE}")
    print("=" * 60)

    return 0 if passed_count == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
