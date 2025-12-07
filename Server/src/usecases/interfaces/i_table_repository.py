from abc import ABC, abstractmethod


class ITableRepository(ABC):
    @abstractmethod
    def save(self, table):
        pass

    @abstractmethod
    def delete(self, table_id):
        pass

    @abstractmethod
    def get_by_id(self, table_id):
        pass

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def update(self, table):
        pass
