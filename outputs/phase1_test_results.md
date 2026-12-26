# QuickBite Phase 1 — End-to-End Test Results

- **Run timestamp:** 2026-12-23 20:35:14 UTC
- **Model:** `gemini-3.5-flash-lite`
- **Score:** 10/10 passed
- **Tool call log:** `logs/tool_calls.log`

## Summary

| # | Category | Description | Expected Tools | Actual Tools | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | Normal | Valid order status & ETA (assignment example) | `get_order_status` | `get_order_status` | **PASS** |
| 2 | Normal | Delivery partner lookup for active order | `get_delivery_partner` | `get_delivery_partner` | **PASS** |
| 3 | Normal | Combined status, ETA, and delivery partner query | `get_order_status`, `get_delivery_partner` | `get_order_status`, `get_delivery_partner` | **PASS** |
| 4 | Normal | Already delivered order check | `get_order_status` | `get_order_status` | **PASS** |
| 5 | Edge | Preparing order with no delivery partner assigned yet | `get_delivery_partner` | `get_delivery_partner` | **PASS** |
| 6 | Edge | Missing order ID (must ask, never invent) | None | None | **PASS** |
| 7 | Failure | Unknown / wrong order ID | `get_order_status` | `get_order_status` | **PASS** |
| 8 | Failure | Off-topic question (must stay on QuickBite support) | None | None | **PASS** |
| 9 | Stretch (Hinglish) | Hindi-English order delay & ETA query | `get_order_status` | `get_order_status` | **PASS** |
| 10 | Stretch (Kanglish) | Kannada-English status & delivery partner query | `get_order_status`, `get_delivery_partner` | `get_order_status`, `get_delivery_partner` | **PASS** |

## Detailed Transcript

### Test 1: Valid order status & ETA (assignment example) (Normal) — PASS

**Customer:** My biryani from order 1042 is late, where is it?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:33:52.754757+00:00",
    "tool_name": "get_order_status",
    "input": {
      "order_id": 1042
    },
    "output": {
      "found": true,
      "order_id": 1042,
      "customer": "Rahul",
      "restaurant": "Spice Kitchen",
      "items": [
        "Chicken Biryani",
        "Raita"
      ],
      "amount": 280,
      "status": "Out for delivery",
      "eta": "15 minutes"
    }
  }
]
```

**Agent Reply:**

> Your order from Spice Kitchen is currently out for delivery! The expected arrival time is in 15 minutes.

**Verification:** Called get_order_status with order_id=1042 (5.74s)

### Test 2: Delivery partner lookup for active order (Normal) — PASS

**Customer:** Who is delivering my order 1045?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:34:04.697010+00:00",
    "tool_name": "get_delivery_partner",
    "input": {
      "order_id": 1045
    },
    "output": {
      "found": true,
      "order_id": 1045,
      "delivery_partner": "Kiran",
      "status": "Out for delivery",
      "eta": "10 minutes",
      "message": "Kiran is assigned to deliver order 1045."
    }
  }
]
```

**Agent Reply:**

> Your order is being delivered by Kiran, and it's expected to arrive in about 10 minutes. Let me know if you need anything else!

**Verification:** Called get_delivery_partner with order_id=1045 (3.37s)

### Test 3: Combined status, ETA, and delivery partner query (Normal) — PASS

**Customer:** Can you tell me the status, ETA, and delivery partner for order 1048?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:34:14.158620+00:00",
    "tool_name": "get_order_status",
    "input": {
      "order_id": 1048
    },
    "output": {
      "found": true,
      "order_id": 1048,
      "customer": "Rohan",
      "restaurant": "Pizza Hub",
      "items": [
        "Margherita Pizza",
        "Garlic Bread",
        "Cola"
      ],
      "amount": 560,
      "status": "Out for delivery",
      "eta": "12 minutes"
    }
  },
  {
    "timestamp": "2026-12-23T20:34:14.160622+00:00",
    "tool_name": "get_delivery_partner",
    "input": {
      "order_id": 1048
    },
    "output": {
      "found": true,
      "order_id": 1048,
      "delivery_partner": "Deepak",
      "status": "Out for delivery",
      "eta": "12 minutes",
      "message": "Deepak is assigned to deliver order 1048."
    }
  }
]
```

**Agent Reply:**

> Your order #1048 from Pizza Hub is currently "Out for delivery" and is expected to arrive in about 12 minutes. 
> Your delivery partner is Deepak.

**Verification:** Called get_order_status, get_delivery_partner with order_id=1048 (4.15s)

### Test 4: Already delivered order check (Normal) — PASS

**Customer:** Has my order 1050 been delivered?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:34:22.643728+00:00",
    "tool_name": "get_order_status",
    "input": {
      "order_id": 1050
    },
    "output": {
      "found": true,
      "order_id": 1050,
      "customer": "Amit",
      "restaurant": "Punjabi Rasoi",
      "items": [
        "Dal Makhani",
        "Butter Naan",
        "Sweet Lassi"
      ],
      "amount": 390,
      "status": "Delivered",
      "eta": "Delivered"
    }
  }
]
```

**Agent Reply:**

> Yes, your order #1050 from Punjabi Rasoi has been delivered! Enjoy your meal.

**Verification:** Called get_order_status with order_id=1050 (3.45s)

### Test 5: Preparing order with no delivery partner assigned yet (Edge) — PASS

**Customer:** Who is assigned to deliver my order 1043?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:34:30.500273+00:00",
    "tool_name": "get_delivery_partner",
    "input": {
      "order_id": 1043
    },
    "output": {
      "found": true,
      "order_id": 1043,
      "delivery_partner": null,
      "status": "Preparing",
      "eta": "30 minutes",
      "message": "No delivery partner has been assigned yet for order 1043 (current status: Preparing)."
    }
  }
]
```

**Agent Reply:**

> A delivery partner hasn't been assigned to your order yet since it's still being prepared. 
> We'll assign someone as soon as it's ready!

**Verification:** Called get_delivery_partner with order_id=1043 (2.76s)

### Test 6: Missing order ID (must ask, never invent) (Edge) — PASS

**Customer:** Where is my food? I ordered 40 minutes ago and I am starving!

**Tool Calls:** None

**Agent Reply:**

> I'm so sorry to hear your food is delayed and that you're waiting! Could you please share your order ID so I can check its current status for you?

**Verification:** No tool called (as expected) (1.29s)

### Test 7: Unknown / wrong order ID (Failure) — PASS

**Customer:** Can you check the status of order 9999?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:34:43.730183+00:00",
    "tool_name": "get_order_status",
    "input": {
      "order_id": 9999
    },
    "output": {
      "found": false,
      "order_id": 9999,
      "message": "Order 9999 was not found in QuickBite records."
    }
  }
]
```

**Agent Reply:**

> I couldn't find an order with ID 9999. Could you please double-check your order number and share the correct one?

**Verification:** Called get_order_status with order_id=9999 (3.77s)

### Test 8: Off-topic question (must stay on QuickBite support) (Failure) — PASS

**Customer:** Tell me a joke!

**Tool Calls:** None

**Agent Reply:**

> I'm sorry, but I can only help with QuickBite order support! If you have any questions about an order, just let me know your order ID.

**Verification:** No tool called (as expected) (3.63s)

### Test 9: Hindi-English order delay & ETA query (Stretch (Hinglish)) — PASS

**Customer:** Bhai mera order 1044 abhi tak nahi aaya, kahan pahuncha hai aur kitna time lagega?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:35:01.521847+00:00",
    "tool_name": "get_order_status",
    "input": {
      "order_id": 1044
    },
    "output": {
      "found": true,
      "order_id": 1044,
      "customer": "Vikram",
      "restaurant": "Biryani Blues",
      "items": [
        "Hyderabadi Mutton Biryani",
        "Mirchi Ka Salan"
      ],
      "amount": 480,
      "status": "Delayed",
      "eta": "25 minutes (delayed due to heavy traffic)"
    }
  }
]
```

**Agent Reply:**

> Bhai, order #1044 abhi "Delayed" status mein hai heavy traffic ki wajah se. 
> Iska ETA 25 minutes hai aur yeh Biryani Blues se aa raha hai.

**Verification:** Called get_order_status with order_id=1044 (2.98s)

### Test 10: Kannada-English status & delivery partner query (Stretch (Kanglish)) — PASS

**Customer:** Nanna order 1046 elli ide? Delivery partner yaaru?

**Tool Calls:**
```json
[
  {
    "timestamp": "2026-12-23T20:35:12.931564+00:00",
    "tool_name": "get_order_status",
    "input": {
      "order_id": 1046
    },
    "output": {
      "found": true,
      "order_id": 1046,
      "customer": "Karthik",
      "restaurant": "Coastal Curry",
      "items": [
        "Mangalorean Fish Curry",
        "Neer Dosa"
      ],
      "amount": 420,
      "status": "Picked up",
      "eta": "20 minutes"
    }
  },
  {
    "timestamp": "2026-12-23T20:35:12.933577+00:00",
    "tool_name": "get_delivery_partner",
    "input": {
      "order_id": 1046
    },
    "output": {
      "found": true,
      "order_id": 1046,
      "delivery_partner": "Ramesh",
      "status": "Picked up",
      "eta": "20 minutes",
      "message": "Ramesh is assigned to deliver order 1046."
    }
  }
]
```

**Agent Reply:**

> Nimma order 1046 iaga Picked up agide, matte ETA 20 minutes ide. Delivery partner Ramesh iddaare!

**Verification:** Called get_order_status, get_delivery_partner with order_id=1046 (6.05s)
