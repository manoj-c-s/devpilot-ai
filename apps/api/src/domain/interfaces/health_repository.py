from abc import ABC, abstractmethod


class IHealthRepository(ABC):

    @abstractmethod
    async def ping_database(self) -> float:
        pass

    @abstractmethod
    async def ping_redis(self) -> float:
        pass
