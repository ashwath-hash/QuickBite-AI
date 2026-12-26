import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def get_order_status(order_id: int) -> str:
    """Returns the delivery status of an order."""
    print(f"Tool called for order: {order_id}")
    return "Out for delivery"

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        tools=[get_order_status]
    )
)

response = chat.send_message("Where is my order 1042?")

print(response.text)