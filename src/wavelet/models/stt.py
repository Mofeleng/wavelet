from abc import abstractmethod, ABC
from typing import Any, AsyncGenerator

class BaseSTTService(ABC):
    @abstractmethod
    async def connect(self) -> None:
        """Establishes the websocket/connection to the STT provider."""
        pass

    @abstractmethod
    async def stream_audio(self, audio_bytes: bytes) -> None:
        """Forwards raw audio bytes to the STT provider."""
        pass

    @abstractmethod
    async def listen(self) -> AsyncGenerator[dict[str, Any], None]:
        """Recieves raw audio from transport."""
        pass

    @abstractmethod
    async def close(self) -> None:
        """Cleans up background tasks and closes active connections"""
        pass

