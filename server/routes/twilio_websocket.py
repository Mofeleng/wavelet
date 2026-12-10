from fastapi import APIRouter, WebSocket, WebSocketDisconnect

twilio_websocket_router = APIRouter()

@twilio_websocket_router.websocket("/twilio")
async def twilio_stream(ws: WebSocket):
    try:
        await ws.accept()
        print("Accepted websocket")
    except WebSocketDisconnect as we:
        print(f"Connection closed with reason: {we.reason}")
    except Exception as e:
        print("Something went wrong")