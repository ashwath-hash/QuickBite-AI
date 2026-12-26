import json

with open("data/orders.json", "r") as file:
    orders = json.load(file)

for order in orders:
    if order["order_id"] == 1042:
        print(order["status"])
        print(order["eta"])