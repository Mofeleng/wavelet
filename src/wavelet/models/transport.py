from abc import abstractmethod, ABC
from typing import Any, AsyncGenerator

class BaseTransportService(ABC):
    @abstractmethod
    async def recieve_audio(self) -> AsyncGenerator[bytes, None]:
        """Yields raw decoded audio bytes from the client."""
        pass

    @abstractmethod
    async def send_audio(self, audio_bytes: bytes) -> None:
        """Sends raw audio bytes back to the client in the expected format."""
        pass

    @abstractmethod
    async def clear_buffer(self) -> None:
        """Clears the client side audio playback buffer (for barge-in/interruption)"""
        pass