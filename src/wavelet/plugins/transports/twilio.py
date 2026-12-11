import json
import base64

from fastapi import WebSocket, WebSocketDisconnect
from src.wavelet.models import BaseTransportService

class TwilioTransport(BaseTransportService):
    def __init__(self, ws: WebSocket):
        self.ws = ws
        self.stream_sid: str | None = None

    async def recieve_audio(self):
        try:
            while True:
                message = await self.ws.receive_text()
                data = json.loads(message)

                match data.get("event"):
                    case "start":
                        self.stream_sid = data["streamSid"]

                    case "media":
                        payload = data["media"]["payload"]
                        yield base64.decode(payload)

                    case "closed":
                        break
        except WebSocketDisconnect:
            raise
        except Exception as e:
            if getattr(e, "code", None) == 1005:
                raise WebSocketDisconnect(code=1005) from e

            raise

    async def send_audio(self, audio_bytes):
        if not self.stream_sid:
            return

        payload = base64.b64encode(audio_bytes).decode("utf-8")

        message = {
            "event": "media",
            "streamSid": self.stream_sid,
            "media": {
                "payload": payload
            }
        }

        try:
            await self.ws.send_json(message)
        except (WebSocketDisconnect, RuntimeError):
            # client closed socket while we were trying to send audio
            pass

    async def clear_buffer(self):
        if not self.stream_sid:
            return

        try:
            await self.ws.send_json({
                "event": "clear",
                "streamSid": self.stream_sid
            })

        except (WebSocketDisconnect, RuntimeError):
            # client closed socket while we were trying to clear audio
            pass