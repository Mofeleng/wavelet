import websockets
import asyncio
import json

from websockets import ClientConnection
from websockets.exceptions import ConnectionClosed
from asyncio import Event, CancelledError

from src.wavelet.models import BaseSTTService

class DeepgramSTT(BaseSTTService):
    def __init__(
        self,
        api_key: str,
        model: str = "flux-general-en",
        encoding: str = "mulaw",
        sample_rate: int = 8000,
        eager_eot_threshold: float = 0.4,
        eot_threshold: float = 0.7
    ):
        self.api_key = api_key
        self.ws: ClientConnection | None = None
        self.stop_event: Event = Event()

        self.url = (
            f"wss://api.deepgram.com/v2/listen?model={model}"
            f"&encoding={encoding}&sample_rate={sample_rate}"
            f"&eager_eot_threshold={eager_eot_threshold}"
            f"&eot_threshold={eot_threshold}"
        )

    async def connect(self):
        self.ws = await websockets.connect(
            self.url,
            additional_headers={
                "Authorization": f"Token { self.api_key}"
            }
        )

    async def stream_audio(self, audio_bytes):
        await self.ws.send(audio_bytes)

    async def listen(self):
        if not self.ws:
            raise RuntimeError("STT client is not connected")

        try:
            async for raw_message in self.ws:
                if self.stop_event.is_set():
                    break

                data = json.loads(raw_message)

                if data.get("type") == "TurnInfo":
                    event_type = data.get("event")

                    match event_type:
                        case "StartOfTurn":
                            yield { "event": event_type }

                        case "EagerEndOfTurn":
                            yield {
                                "event": event_type,
                                "transcript": data.get("transcript", ""),
                                "turn_index": data.get("turn_index")
                            }

                        case "TurnResumed":
                            yield {
                                "event": event_type,
                                "turn_index": data.get("turn_index")
                            }

                        case "EndOfTurn":
                            yield {
                                "event": event_type,
                                "transcript": data.get("transcript", ""),
                                "turn_index": data.get("turn_index")
                            }
        except ConnectionClosed as cc:
            raise Exception("Connection closed") from cc

        except CancelledError as ce:
            raise Exception("Task was cancelled") from ce

    async def close(self):
        self.stop_event.set()
        
        if self.ws:
            await self.ws.close()