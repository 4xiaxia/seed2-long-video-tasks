"""WebSocket endpoint for real-time updates."""

import json
import logging
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.core.security import decode_token

router = APIRouter()
logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections."""

    def __init__(self) -> None:
        """Initialize connection manager."""
        self.active_connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: int) -> None:
        """
        Accept and register a new WebSocket connection.

        Args:
            websocket: WebSocket connection
            user_id: User ID
        """
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        logger.info(f"WebSocket connected for user {user_id}")

    def disconnect(self, websocket: WebSocket, user_id: int) -> None:
        """
        Unregister a WebSocket connection.

        Args:
            websocket: WebSocket connection
            user_id: User ID
        """
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        logger.info(f"WebSocket disconnected for user {user_id}")

    async def send_personal_message(self, message: dict, user_id: int) -> None:
        """
        Send a message to a specific user.

        Args:
            message: Message to send
            user_id: User ID
        """
        if user_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Error sending message to user {user_id}: {e}")
                    disconnected.add(connection)

            # Clean up disconnected connections
            for connection in disconnected:
                self.disconnect(connection, user_id)

    async def broadcast(self, message: dict) -> None:
        """
        Broadcast a message to all connected users.

        Args:
            message: Message to broadcast
        """
        for user_id in list(self.active_connections.keys()):
            await self.send_personal_message(message, user_id)


# Global connection manager
manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str | None = None) -> None:
    """
    WebSocket endpoint for real-time updates.

    Args:
        websocket: WebSocket connection
        token: JWT token for authentication

    Message format:
        {
            "type": "video_processing" | "generation_update" | "export_progress",
            "data": {...}
        }
    """
    if not token:
        await websocket.close(code=1008, reason="Missing authentication token")
        return

    # Verify token
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        await websocket.close(code=1008, reason="Invalid authentication token")
        return

    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=1008, reason="Invalid user ID")
        return

    await manager.connect(websocket, user_id)

    try:
        while True:
            # Receive messages from client (ping/pong for keepalive)
            data = await websocket.receive_text()
            try:
                message = json.loads(data)

                # Handle ping/pong
                if message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})

            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON from user {user_id}: {data}")

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
        logger.info(f"WebSocket disconnected for user {user_id}")


async def send_progress_update(
    user_id: int, update_type: str, data: dict
) -> None:
    """
    Send progress update to user via WebSocket.

    Args:
        user_id: User ID
        update_type: Type of update
        data: Update data
    """
    message = {"type": update_type, "data": data}
    await manager.send_personal_message(message, user_id)


# Example usage in Celery tasks:
# from app.api.websocket import send_progress_update
# await send_progress_update(
#     user_id=1,
#     update_type="export_progress",
#     data={"export_id": 123, "progress": 45.5}
# )
