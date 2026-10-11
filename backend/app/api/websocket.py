"""WebSocket endpoints for real-time updates."""
import logging
import json
from typing import Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)

ws_router = APIRouter()

# Connected clients
connected_clients: Set[WebSocket] = set()


@ws_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await websocket.accept()
    connected_clients.add(websocket)
    logger.info(f"WebSocket client connected. Total: {len(connected_clients)}")
    
    try:
        while True:
            # Keep connection alive, handle incoming messages
            data = await websocket.receive_text()
            # Could handle client requests here (e.g., "refresh")
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        connected_clients.discard(websocket)
        logger.info(f"WebSocket client disconnected. Total: {len(connected_clients)}")
    except Exception as e:
        connected_clients.discard(websocket)
        logger.error(f"WebSocket error: {e}")


async def broadcast_update(message: dict):
    """Broadcast a message to all connected clients."""
    global connected_clients
    if not connected_clients:
        return

    message_str = json.dumps(message)
    disconnected = set()

    # Iterate over a copy to avoid mutation-during-iteration issues
    for client in list(connected_clients):
        try:
            await client.send_text(message_str)
        except Exception:
            disconnected.add(client)

    # Clean up disconnected clients
    connected_clients -= disconnected
