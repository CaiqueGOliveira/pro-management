class Facade:
    def __init__(self, container):
        self.table_controller = container.get_controller("TableController")

    def get_table(self, table_id):
        return self.table_controller.get_table(table_id=table_id)

    def create_table(self, number):
        response = self.table_controller.create_table(number=number)
        return response

    def delete_table(self, table_id):
        return self.table_controller.delete_table(table_id=table_id)

    def add_item(self, table_id, product_id, qty):
        return self.table_controller.add_item(table_id, product_id, qty)
