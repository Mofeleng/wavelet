from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from wavelet import WaveletVoicePipeline

from wavelet.plugins.stt import DeepgramSTT
from wavelet.plugins.tts import DeepgramTTS
from wavelet.plugins.agents import VoiceAgent
from wavelet.plugins.transports import TwilioTransport
from tests.pipeline.agent_graph import graph

from tests.utils import get_env

stream_router = APIRouter()

deepgram_api_key = get_env("DEEPGRAM_API_KEY")

@stream_router.websocket("/twilio")
async def twilio_stream(ws: WebSocket):
    await ws.accept()
    print("Enter")

    transport = TwilioTransport(ws)
    stt = DeepgramSTT(deepgram_api_key)
    tts = DeepgramTTS(deepgram_api_key)
    agent = VoiceAgent(graph, "1")

    pipeline = WaveletVoicePipeline(
        stt=stt,
        tts=tts,
        transport=transport,
        agent=agent
    )

    try:
        async with pipeline:
            await pipeline.wait_until_done()

    except WebSocketDisconnect:
        print("Caller hung up")

    except Exception as e:
        print(f"Pipeline error: {e}")
