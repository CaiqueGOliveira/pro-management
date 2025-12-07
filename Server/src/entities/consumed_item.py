import uuid


class ConsumedItem:
    def __init__(self, product_id, product_name, product_price, quantity):
        self.id = uuid.uuid4()
        self.product_id = product_id
        self.product_name = product_name
        self.product_price = product_price
        self.quantity = quantity
        self.subtotal = product_price * quantity

    def to_dict(self):
        return {
            "id": str(self.id),
            "product_id": str(self.product_id),
            "product_name": str(self.product_name),
            "product_price": str(self.product_price),
            "quantity": str(self.quantity),
            "subtotal": str(self.subtotal),
        }
