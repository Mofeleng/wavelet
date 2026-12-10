from abc import abstractmethod, ABC
from typing import Any, AsyncGenerator

class BaseTTSService(ABC):
    @abstractmethod
    async def connect(self) -> None:
        """Connects to the TTS Provider"""
        pass

    @abstractmethod
    async def send_transcript(self, text: str) -> None:
        """Sends transcripts to TTS provider for audio conversion"""
        pass

    @abstractmethod
    async def flush(self) -> None:
        """Synthesizes buffered text"""
        pass

    @abstractmethod
    async def stream_audio(self):
        """Yields raw audio chunks from TTS provider"""
        pass

    @abstractmethod
    async def clear_buffer(self) -> None:
        """Clears the TTS buffer"""
        pass

    @abstractmethod
    async def close(self) -> None:
        """Cleans up background tasks and closes active connections"""
        pass