from .interfaces.i_table_repository import ITableRepository


class TableUseCase:
    def __init__(self, repo: ITableRepository, table_entity):
        self.repo = repo
        self.table = table_entity

    def create(self, number):
        table = self.table(number)
        result = self.repo.save(table)
        return result
