import json
import asyncio
import websockets

from asyncio import Task, Queue, CancelledError, QueueEmpty
from websockets import ClientConnection
from websockets.exceptions import ConnectionClosed

from wavelet.models import BaseTTSService

class DeepgramTTS(BaseTTSService):
    def __init__(
        self,
        api_key: str,
        model: str = "aura-2-aries-en",
        encoding: str = "mulaw",
        sample_rate: int = 8000
    ):
        self.api_key = api_key
        
        self.ws: ClientConnection | None = None
        self._reader_task: Task | None = None
        
        self.audio_queue: Queue[bytes] = Queue()

        self.url = (
            f"wss://api.deepgram.com/v1/speak?model={model}"
            f"&encoding={encoding}&sample_rate={sample_rate}"
            f"&container=none"
        )

    async def _read_ws_loop(self):
        """Single persistant reader consuming the websocket"""
        try:
            async for message in self.ws:
                if isinstance(message, bytes):
                    await self.audio_queue.put(message)
                elif isinstance(message, str):
                    data = json.loads(message)

                    if data.get("type") == "Flushed":
                        await self.audio_queue.put(b"")

        except ConnectionClosed as cc:
            raise Exception("TTS Connection was closed") from cc

        except CancelledError as ce:
            raise Exception("Reader task was cancelled") from ce
        
    async def connect(self):
        self.ws = await websockets.connect(
            self.url,
            additional_headers={
                "Authorization": f"Token {self.api_key}"
            }
        )

        self._reader_task = asyncio.create_task(self._read_ws_loop())

    async def send_transcript(self, text):
        if self.ws and text:
            payload = json.dumps({"type": "Speak", "text": text})
            await self.ws.send(payload)
            
    async def flush(self):
        """Forces the Deepgram TTS to synthesize buffered text immediately."""
        if self.ws:
            await self.ws.send(json.dumps({"type": "Flush"}))

    async def clear_buffer(self):
        """Clears all locally queued audio and tells Deepgram to stop audio output."""
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
                self.audio_queue.task_done()
            except QueueEmpty:
                break

        if self.ws:
            try:
                await self.ws.send(json.dumps({"type": "Clear"}))
            except:
                pass # TODO: Write exception

    async def stream_audio(self):
        """Yields raw audio chunks consumed from the queue"""
        while True:
            chunk = await self.audio_queue.get()
            self.audio_queue.task_done()
            yield chunk

            if chunk == b"":
                break

    async def close(self):
        if self._reader_task:
            self._reader_task.cancel()
            await asyncio.gather(self._reader_task, return_exceptions=True)

        if self.ws:
            await self.ws.send(json.dumps({"type": "Close"}))
            await self.ws.close()
            self.ws = None