from enum import Enum
import uuid


class Status(Enum):
    FREE = 0
    OCUPIED = 1
    CLOSED = 2


class Table:
    def __init__(self, number):
        self.id = uuid.uuid4()
        self.number = number
        self.status = Status["FREE"]
        self.ocupationTax = 0
        self.itens = None
        self.total = 0

    def to_dict(self):
        return {
            "id": str(self.id),
            "number": str(self.number),
            "status": str(self.status),
            "ocupationTax": str(self.ocupationTax),
            "itens": str(self.itens),
            "total": str(self.total),
        }
