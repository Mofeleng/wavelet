import re

from src.wavelet.models import BaseAgentService
from langchain.messages import HumanMessage

from langchain_core.runnables import Runnable

class VoiceAgent(BaseAgentService):
    def __init__(
        self,
        graph: Runnable,
        thread_id: str | None
    ):
        self.graph = graph
        self.thread_id = thread_id

    async def astream_response(self, transcript):
        buffer = ""
        SENTENCE_SPLIT_REGEX = re.compile(r'(?<=[.!?;\n])\s+')

        async for event in self.graph.astream_events(
            { "messages": [HumanMessage(content=transcript)] },
            config={ "configurable": { "thread_id": self.thread_id } },
            version="v2"
        ):
            if event["event"] == "on_chat_model_stream":
                data = event["data"]
                text = data["chunk"].content

                if not text:
                    continue

                buffer += text
                parts = SENTENCE_SPLIT_REGEX.split(buffer)

                for clause in parts[:-1]:
                    cleaned = clause.strip()

                    if cleaned:
                        yield cleaned

                buffer = parts[-1]

            if buffer.strip():
                yield buffer.strip()
