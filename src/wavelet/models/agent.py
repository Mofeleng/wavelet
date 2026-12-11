from abc import ABC, abstractmethod
from typing import AsyncGenerator

class BaseAgentService(ABC):
    @abstractmethod
    async def astream_response(self, transcript: str) -> AsyncGenerator[str, None]:
        """Accepts user transcript and streams back a response from an llm token by token"""
        pass