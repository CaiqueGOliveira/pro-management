class TableController:
    def __init__(self, usecase):
        self.usecase = usecase

    def create_table(self, number):
        response = self.usecase.create(number=number)
        return response
