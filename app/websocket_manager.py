import json
import logging
from typing import Dict, Set, Optional
from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

from app.config import settings
from app.models import User, UserStatus
from app.crud import update_user_status, get_room_members, is_user_in_room
from app.schemas import WSMessageResponse
from datetime import datetime

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manage WebSocket connections and message broadcasting."""

    def __init__(self):
        # Map: room_id -> Set of WebSocket connections
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # Map: WebSocket -> user_id
        self.connection_users: Dict[WebSocket, int] = {}
        # Redis client for pub/sub (optional, for horizontal scaling)
        self.redis_client: Optional[redis.Redis] = None

    async def init_redis(self):
        """Initialize Redis connection for pub/sub."""
        try:
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                password=settings.REDIS_PASSWORD,
                decode_responses=True
            )
            await self.redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Running without Redis.")
            self.redis_client = None

    async def close_redis(self):
        """Close Redis connection."""
        if self.redis_client:
            await self.redis_client.close()

    async def connect(
        self,
        websocket: WebSocket,
        room_id: int,
        user: User,
        db: AsyncSession
    ):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()

        # Add to active connections
        if room_id not in self.active_connections:
            self.active_connections[room_id] = set()
        self.active_connections[room_id].add(websocket)
        self.connection_users[websocket] = user.id

        # Update user status to online
        await update_user_status(db, user.id, UserStatus.ONLINE)

        # Notify room about user joining
        join_message = WSMessageResponse(
            type="user_joined",
            data={
                "user_id": user.id,
                "username": user.username,
                "room_id": room_id,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        await self.broadcast(room_id, join_message.model_dump())

        logger.info(f"User {user.username} connected to room {room_id}")

    async def disconnect(
        self,
        websocket: WebSocket,
        room_id: int,
        db: AsyncSession
    ):
        """Remove WebSocket connection and update status."""
        if room_id in self.active_connections:
            self.active_connections[room_id].discard(websocket)
            if not self.active_connections[room_id]:
                del self.active_connections[room_id]

        user_id = self.connection_users.pop(websocket, None)

        if user_id:
            # Check if user has other active connections
            user_still_connected = any(
                uid == user_id for uid in self.connection_users.values()
            )

            if not user_still_connected:
                # Update user status to offline
                user = await update_user_status(db, user_id, UserStatus.OFFLINE)

                # Notify room about user leaving
                if user:
                    leave_message = WSMessageResponse(
                        type="user_left",
                        data={
                            "user_id": user.id,
                            "username": user.username,
                            "room_id": room_id,
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    )
                    await self.broadcast(room_id, leave_message.model_dump())
                    logger.info(f"User {user.username} disconnected from room {room_id}")

    async def broadcast(self, room_id: int, message: dict):
        """Broadcast message to all connections in a room."""
        if room_id not in self.active_connections:
            return

        message_json = json.dumps(message)

        # Send to all WebSocket connections in the room
        disconnected = set()
        for connection in self.active_connections[room_id]:
            try:
                await connection.send_text(message_json)
            except Exception as e:
                logger.error(f"Error sending message: {e}")
                disconnected.add(connection)

        # Clean up disconnected connections
        for connection in disconnected:
            self.active_connections[room_id].discard(connection)

        # Publish to Redis for multi-server setup
        if self.redis_client:
            try:
                await self.redis_client.publish(
                    f"room:{room_id}",
                    message_json
                )
            except Exception as e:
                logger.error(f"Redis publish error: {e}")

    async def send_personal_message(self, websocket: WebSocket, message: dict):
        """Send message to specific WebSocket connection."""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")

    async def get_online_users(self, room_id: int, db: AsyncSession) -> list:
        """Get list of online users in a room."""
        members = await get_room_members(db, room_id)
        online_users = [
            {
                "user_id": member.user.id,
                "username": member.user.username,
                "status": member.user.status.value
            }
            for member in members
            if member.user.status == UserStatus.ONLINE
        ]
        return online_users


# Global connection manager instance
manager = ConnectionManager()
