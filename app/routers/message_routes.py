from typing import List, Optional
from fastapi import (
    APIRouter, Depends, HTTPException, status,
    UploadFile, File, Form, BackgroundTasks
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import MessageResponse
from app.auth import get_current_user
from app.crud import (
    create_message, get_room_messages, is_user_in_room,
    get_room_members, get_user_by_id
)
from app.models import User, MessageType
from app.file_manager import file_manager
from app.email_utils import send_new_message_notification
from app.utils import truncate_text
import logging

router = APIRouter(prefix="/messages", tags=["Messages"])
logger = logging.getLogger(__name__)


@router.get("/room/{room_id}", response_model=List[MessageResponse])
async def get_messages(
    room_id: int,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get message history for a room."""
    # Verify user is a member of the room
    is_member = await is_user_in_room(db, room_id, current_user.id)
    if not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this room"
        )

    messages = await get_room_messages(db, room_id, skip, limit)
    return [
        MessageResponse(
            id=msg.id,
            room_id=msg.room_id,
            sender_id=msg.sender_id,
            sender_username=msg.sender.username,
            content=msg.content,
            message_type=msg.message_type,
            file_url=msg.file_url,
            file_name=msg.file_name,
            file_size=msg.file_size,
            created_at=msg.created_at
        )
        for msg in messages
    ]


@router.post("/text", response_model=MessageResponse)
async def send_text_message(
    room_id: int = Form(...),
    content: str = Form(...),
    background_tasks: BackgroundTasks = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Send a text message to a room."""
    # Verify user is a member
    is_member = await is_user_in_room(db, room_id, current_user.id)
    if not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this room"
        )

    # Create message
    message = await create_message(
        db,
        room_id=room_id,
        sender_id=current_user.id,
        content=content,
        message_type=MessageType.TEXT
    )

    # Send email notifications in background
    if background_tasks:
        background_tasks.add_task(
            notify_room_members,
            db, room_id, current_user.id, current_user.username, content
        )

    return MessageResponse(
        id=message.id,
        room_id=message.room_id,
        sender_id=message.sender_id,
        sender_username=current_user.username,
        content=message.content,
        message_type=message.message_type,
        file_url=message.file_url,
        file_name=message.file_name,
        file_size=message.file_size,
        created_at=message.created_at
    )


@router.post("/upload", response_model=MessageResponse)
async def send_file_message(
    room_id: int = Form(...),
    file: UploadFile = File(...),
    caption: Optional[str] = Form(None),
    background_tasks: BackgroundTasks = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload and send a file (image/video/audio/document) to a room."""
    # Verify user is a member
    is_member = await is_user_in_room(db, room_id, current_user.id)
    if not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this room"
        )

    # Save file
    file_url, message_type, file_size = await file_manager.save_file(file)

    # Create message
    message = await create_message(
        db,
        room_id=room_id,
        sender_id=current_user.id,
        content=caption,
        message_type=message_type,
        file_url=file_url,
        file_name=file.filename,
        file_size=file_size
    )

    # Send email notifications in background
    if background_tasks:
        notification_text = f"Sent a {message_type.value}"
        if caption:
            notification_text += f": {caption}"
        background_tasks.add_task(
            notify_room_members,
            db, room_id, current_user.id, current_user.username, notification_text
        )

    return MessageResponse(
        id=message.id,
        room_id=message.room_id,
        sender_id=message.sender_id,
        sender_username=current_user.username,
        content=message.content,
        message_type=message.message_type,
        file_url=message.file_url,
        file_name=message.file_name,
        file_size=message.file_size,
        created_at=message.created_at
    )


async def notify_room_members(
    db: AsyncSession,
    room_id: int,
    sender_id: int,
    sender_name: str,
    message_preview: str
):
    """Send email notifications to all room members except sender."""
    try:
        members = await get_room_members(db, room_id)

        for member in members:
            # Skip sender
            if member.user_id == sender_id:
                continue

            # Skip if user is online (they'll see it in real-time)
            if member.user.status.value == "online":
                continue

            # Send email notification
            try:
                await send_new_message_notification(
                    recipient_email=member.user.email,
                    sender_name=sender_name,
                    room_name=f"Room {room_id}",  # Could fetch actual room name
                    message_preview=truncate_text(message_preview, 100)
                )
            except Exception as e:
                logger.error(f"Failed to send email to {member.user.email}: {e}")
    except Exception as e:
        logger.error(f"Error in notify_room_members: {e}")
