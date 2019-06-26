from abc import ABC, abstractmethod

class Client(ABC):
    @abstractmethod
    def received_broadcast(self, msg):
        pass

    @abstractmethod
    def received_notification(self, msg):
        pass

    @abstractmethod
    def received_request(self, msg):
        pass