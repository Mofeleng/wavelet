import asyncio
from asyncio import Task, CancelledError

from src.wavelet.models import (
    BaseAgentService,
    BaseSTTService,
    BaseTransportService,
    BaseTTSService
)

class WaveletVoicePipeline:
    def __init__(
        self,
        stt: BaseSTTService,
        tts: BaseTTSService,
        agent: BaseAgentService,
        transport: BaseTransportService
    ):
        self.stt = stt
        self.tts = tts
        self.agent = agent
        self.transport = transport

        self._eager_turn_index: int | None = None
        self._tasks: list[Task] = []
        self._current_turn_task: Task | None = None

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.stop()

    async def start(self):
        """Connects dependencies and starts up background listening tasks."""
        await self.stt.connect()
        await self.tts.connect()

        self._tasks.append(asyncio.create_task(self._inbound_loop()))
        self._tasks.append(asyncio.create_task(self._outbound_loop()))

    async def wait_until_done(self):
        """Keeps the route alive while background loops run."""
        if not self._tasks:
            return

        done, _ = await asyncio.wait(
            self._tasks,
            return_when=asyncio.FIRST_EXCEPTION
        )

        for task in done:
            if not task.cancelled() and task.exception():
                raise task.exception()
            
    async def _push_tts_to_transport(self):
        """Reads synthesized audio chunks from TTS socket and forwards it to the transport"""
        async for audio_chunk in self.tts.stream_audio():
            if audio_chunk == b"":
                break

            await self.transport.send_audio(audio_chunk)

    async def _process_turn(self, transcript: str):
        """Streams LLM tokens into TTS and pumps TTS audio out to transport"""
        tts_worker = asyncio.create_task(self._push_tts_to_transport())

        try:
            async for chunk in self.agent.astream_response(transcript):
                await self.tts.send_transcript(chunk)

            await self.tts.flush() # Flush TTS to signal end of turn
            await tts_worker # TODO: Inspect if putting this in async for speads up TTS out

        except CancelledError:
            tts_worker.cancel()
            await asyncio.gather(tts_worker, return_exceptions=True)
            await self.tts.clear_buffer()
            raise

    async def _cancel_current_turn(self):
        """Cancels any ongoing processing and flushes output buffers"""
        if self._current_turn_task and not self._current_turn_task.done():
            self._current_turn_task.cancel()
            await asyncio.gather(self._current_turn_task, return_exceptions=True)

        await self.transport.clear_buffer()
        await self.tts.clear_buffer()

    async def stop(self):
        if self._current_turn_task and not self._current_turn_task.done():
            self._current_turn_task.cancel()

        for task in self._tasks:
            task.cancel()

        await asyncio.gather(*self._tasks, return_exceptions=True)
        await self.stt.close()
        await self.tts.close()


    async def _inbound_loop(self):
        """Reads audio chunks from transport and streams them into the STT."""
        async for audio_chunk in self.transport.recieve_audio():
            await self.stt.stream_audio(audio_chunk)

    async def _outbound_loop(self):
        """
        Responsible for sending audio from TTS back to transport:
        1. Recieves events from STT
        2. Interacts with Agent (Sends transcripts, handles barge-in/interruptions)
        3. Sends agent transcripts to TTS
        4. Sends TTS output back to transport
        """
        async for event in self.stt.listen():
            event_type = event.get("event")
            transcript = event.get("transcript", "")
            turn_index = event.get("turn_index")

            match event_type:
                case "StartOfTurn":
                    self._eager_turn_index = None
                    await self._cancel_current_turn()

                case "EagerEndOfTurn":
                    if not transcript:
                        continue

                    self._eager_turn_index = turn_index
                    await self._cancel_current_turn() # Cancel any turns before starting a new one
                    self._current_turn_task = asyncio.create_task(self._process_turn(transcript))

                case "TurnResumed":
                    self._eager_turn_index = None
                    await self._cancel_current_turn()

                case "EndOfTurn":
                    if self._eager_turn_index == turn_index:
                        self._eager_turn_index = None
                        continue

                    if not transcript:
                        continue

                    self._current_turn_task = asyncio.create_task(self._process_turn(transcript))
