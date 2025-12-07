from container import Container
from facade import Facade

container = Container()
facade = Facade(container)


def get_facade():
    return facade
