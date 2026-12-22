from fastapi import FastAPI

from tests.pipeline.server.routes import (stream_router, webhook_router)

app = FastAPI()

app.include_router(stream_router, prefix="/api/v1/ws/stream", tags=["audio streams"])
app.include_router(webhook_router, prefix="/api/v1/webhook", tags=["webhooks"])