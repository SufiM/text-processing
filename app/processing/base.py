from abc import ABC, abstractmethod
from typing import Any


class TextProcessor(ABC):

    @abstractmethod
    async def process(self, text: str) -> dict[str, Any]:
        raise NotImplementedError
