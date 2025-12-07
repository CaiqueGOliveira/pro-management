import uuid
import time


class Product:
    def __init__(self, name, category, price):
        self.id = uuid.uuid4()
        self.name = name
        self.price = price
        self.category = category
        self.created_at = time.localtime
        
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": str(self.name),
            "price": str(self.price),
            "category": str(self.category),
            "created_at": str(self.created_at),
        }
