import pytest
import os
from wavelet.plugins.stt import DeepgramSTT

@pytest.fixture
def stt():
    api_key = os.getenv("DEEPGRAM_API_KEY")

    if not api_key:
        pytest.skip("Deepgram API key not provided")

    return DeepgramSTT(api_key)

@pytest.fixture
async def connected_stt(stt):
    await stt.connect()

    try:
        yield stt

    finally:
        stt.close()

async def test_connection(stt):
    await stt.connect()
    await stt.close()