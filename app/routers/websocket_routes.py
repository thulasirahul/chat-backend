import json
import logging
from datetime import datetime
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.websocket_manager import manager
from app.auth import verify_websocket_token
from app.crud import is_user_in_room, create_message, get_room_by_id
from app.schemas import WSMessageResponse, MessageResponse
from app.models import MessageType

router = APIRouter(tags=["WebSocket"])
logger = logging.getLogger(__name__)


@router.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: int,
    token: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    WebSocket endpoint for real-time chat in a specific room.

    Authentication: Pass JWT token as query parameter
    Example: ws://localhost:8000/ws/1?token=your_jwt_token
    """
    # Verify authentication
    user = await verify_websocket_token(token, db)
    if not user:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # Verify room exists
    room = await get_room_by_id(db, room_id)
    if not room:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # Verify user is a member of the room
    is_member = await is_user_in_room(db, room_id, user.id)
    if not is_member:
        await websocket.close(code=status.WS_1003_UNSUPPORTED_DATA)
        return

    # Connect to room
    await manager.connect(websocket, room_id, user, db)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()

            try:
                message_data = json.loads(data)
                message_type_str = message_data.get("message_type", "text")
                content = message_data.get("content", "")

                # Convert string to MessageType enum
                try:
                    message_type = MessageType(message_type_str)
                except ValueError:
                    message_type = MessageType.TEXT

                # Save message to database
                db_message = await create_message(
                    db,
                    room_id=room_id,
                    sender_id=user.id,
                    content=content,
                    message_type=message_type
                )

                # Broadcast message to all connected clients in the room
                broadcast_data = WSMessageResponse(
                    type="message",
                    data={
                        "id": db_message.id,
                        "room_id": room_id,
                        "sender_id": user.id,
                        "sender_username": user.username,
                        "content": content,
                        "message_type": message_type.value,
                        "created_at": db_message.created_at.isoformat()
                    }
                )

                await manager.broadcast(room_id, broadcast_data.model_dump())

            except json.JSONDecodeError:
                error_msg = {"type": "error", "data": {"message": "Invalid JSON format"}}
                await manager.send_personal_message(websocket, error_msg)
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                error_msg = {"type": "error", "data": {"message": "Error processing message"}}
                await manager.send_personal_message(websocket, error_msg)

    except WebSocketDisconnect:
        await manager.disconnect(websocket, room_id, db)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await manager.disconnect(websocket, room_id, db)
