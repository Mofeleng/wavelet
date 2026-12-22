from fastapi import APIRouter, Response
from tests.utils import get_env

webhook_router = APIRouter()

WEBSOCKET_URL = get_env("TWILIO_WEBSOCKET_URL")

@webhook_router.post("/twilio")
def handle_incoming_call():
    response = (
        f"<?xml version='1.0' encoding='utf-8'?>"
        f"<Response>"
            f"<Say>This call may be monitored or recorded</Say>"
            f"<Connect>"
                f"<Stream url='{WEBSOCKET_URL}' />"
            f"</Connect>"
        f"</Response>"
    )

    return Response(content=response, media_type="application/xml")


