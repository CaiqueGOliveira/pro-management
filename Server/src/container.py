from entities.table import Table
from entities.consumed_item import ConsumedItem
from entities.product import Product

from usecases.table_usecase import TableUseCase
from infra.repositories.tables_repository import TableRepository
from adapters.controllers.table_controller import TableController


class Container:
    def __init__(self):
        self.entities = {}
        self.usecases = {}
        self.controllers = {}
        self.repositories = {}

        self.load_entities()
        self.load_repositories()
        self.load_usecases()
        self.load_controllers()

    def load_entities(self):
        self.entities[Table] = Table
        self.entities[ConsumedItem] = ConsumedItem
        self.entities[Product] = Product

    def load_repositories(self):
        self.repositories[TableRepository] = TableRepository("../migrations/proapp.db")

    def load_usecases(self):
        table_repo = self.repositories[TableRepository]
        table_entity = self.entities[Table]
        self.usecases["TableUseCase"] = TableUseCase(table_repo, table_entity)

    def load_controllers(self):
        table_usecase = self.usecases["TableUseCase"]
        self.controllers["TableController"] = TableController(table_usecase)

    def get_entity(self, name):
        return self.entities.get(name)

    def get_usecase(self, name):
        return self.usecases.get(name)

    def get_controller(self, name):
        return self.controllers.get(name)

    def get_repository(self, name):
        return self.repositories.get(name)
