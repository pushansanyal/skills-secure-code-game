"""Validate order balances using bounded decimal amounts."""
from collections import namedtuple
from decimal import Decimal, InvalidOperation

Order = namedtuple("Order", "id items")
Item = namedtuple("Item", "type description amount quantity")

MAX_ITEM_AMOUNT = Decimal("100000")
MAX_QUANTITY = 100
MAX_TOTAL = Decimal("1000000")


def validorder(order: Order):
    payments = Decimal(0)
    expenses = Decimal(0)

    for item in order.items:
        if item.type not in ("payment", "product"):
            return "Invalid item type: %s" % item.type
        try:
            amount = Decimal(str(item.amount))
        except (InvalidOperation, ValueError):
            continue
        if not amount.is_finite() or abs(amount) > MAX_ITEM_AMOUNT:
            continue
        if item.type == "payment":
            payments += amount
        elif type(item.quantity) is int and 0 < item.quantity <= MAX_QUANTITY and amount > 0:
            expenses += amount * item.quantity

    if abs(payments) > MAX_TOTAL or expenses > MAX_TOTAL:
        return "Total amount payable for an order exceeded"
    if payments != expenses:
        return "Order ID: %s - Payment imbalance: $%0.2f" % (order.id, payments - expenses)
    return "Order ID: %s - Full payment received!" % order.id
