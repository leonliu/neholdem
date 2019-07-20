from abc import ABC, abstractmethod
from pyholdem.api.constants import Constants


class Client(ABC):

    def __init__(self):
        self._table_id = None
        self._player_id = None

    @abstractmethod
    def received_message(self, msg):
        pass

    @abstractmethod
    def received_notification(self, msg):
        pass

    @abstractmethod
    def received_request(self, msg):
        pass
