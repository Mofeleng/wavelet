from wavelet import WaveletVoicePipeline

from wavelet.plugins.stt import DeepgramSTT
from wavelet.plugins.tts import DeepgramTTS
from wavelet.plugins.agents import VoiceAgent
from wavelet.plugins.transports import TwilioTransport

from tests.utils import get_env

async def test_pipeline():
    deepgram_api_key = get_env("DEEPGRAM_API_KEY")

    stt = DeepgramSTT(deepgram_api_key)
    tts = DeepgramTTS(deepgram_api_key)

    transport = TwilioTransport()
    agent = VoiceAgent()

    pipeline = WaveletVoicePipeline(
        stt,
        tts,
        agent,
        transport
    )
