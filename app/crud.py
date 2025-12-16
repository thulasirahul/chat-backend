from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, delete
from sqlalchemy.orm import selectinload
from typing import Optional, List
from datetime import datetime

from app.models import User, Room, Message, RoomMember, UserStatus, MessageType
from app.schemas import UserCreate, RoomCreate, MessageCreate
from app.auth import get_password_hash


# User CRUD
async def create_user(db: AsyncSession, user: UserCreate) -> User:
    """Create a new user."""
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password,
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
    """Get user by username."""
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """Get user by email."""
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    """Get user by ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def update_user_status(db: AsyncSession, user_id: int, status: UserStatus):
    """Update user online status."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user:
        user.status = status
        await db.commit()
        await db.refresh(user)
    return user


# Room CRUD
async def create_room(db: AsyncSession, room: RoomCreate, creator_id: int) -> Room:
    """Create a new chat room."""
    db_room = Room(
        name=room.name,
        description=room.description,
        is_private=room.is_private,
        created_by=creator_id,
    )
    db.add(db_room)
    await db.commit()
    await db.refresh(db_room)

    # Add creator as admin member
    await add_room_member(db, db_room.id, creator_id, is_admin=True)

    return db_room


async def get_room_by_id(db: AsyncSession, room_id: int) -> Optional[Room]:
    """Get room by ID."""
    result = await db.execute(select(Room).where(Room.id == room_id))
    return result.scalar_one_or_none()


async def get_rooms(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Room]:
    """Get all rooms."""
    result = await db.execute(select(Room).offset(skip).limit(limit))
    return result.scalars().all()


async def get_user_rooms(db: AsyncSession, user_id: int) -> List[Room]:
    """Get all rooms a user is a member of."""
    result = await db.execute(
        select(Room)
        .join(RoomMember)
        .where(RoomMember.user_id == user_id)
        .order_by(Room.created_at.desc())
    )
    return result.scalars().all()


# Room Member CRUD
async def add_room_member(
    db: AsyncSession,
    room_id: int,
    user_id: int,
    is_admin: bool = False
) -> RoomMember:
    """Add a user to a room."""
    db_member = RoomMember(
        room_id=room_id,
        user_id=user_id,
        is_admin=is_admin,
    )
    db.add(db_member)
    await db.commit()
    await db.refresh(db_member)
    return db_member


async def remove_room_member(db: AsyncSession, room_id: int, user_id: int):
    """Remove a user from a room."""
    await db.execute(
        delete(RoomMember).where(
            and_(RoomMember.room_id == room_id, RoomMember.user_id == user_id)
        )
    )
    await db.commit()


async def get_room_members(db: AsyncSession, room_id: int) -> List[RoomMember]:
    """Get all members of a room with user information."""
    result = await db.execute(
        select(RoomMember)
        .options(selectinload(RoomMember.user))
        .where(RoomMember.room_id == room_id)
    )
    return result.scalars().all()


async def is_user_in_room(db: AsyncSession, room_id: int, user_id: int) -> bool:
    """Check if user is a member of the room."""
    result = await db.execute(
        select(RoomMember).where(
            and_(RoomMember.room_id == room_id, RoomMember.user_id == user_id)
        )
    )
    return result.scalar_one_or_none() is not None


# Message CRUD
async def create_message(
    db: AsyncSession,
    room_id: int,
    sender_id: int,
    content: Optional[str] = None,
    message_type: MessageType = MessageType.TEXT,
    file_url: Optional[str] = None,
    file_name: Optional[str] = None,
    file_size: Optional[int] = None,
) -> Message:
    """Create a new message."""
    db_message = Message(
        room_id=room_id,
        sender_id=sender_id,
        content=content,
        message_type=message_type,
        file_url=file_url,
        file_name=file_name,
        file_size=file_size,
    )
    db.add(db_message)
    await db.commit()
    await db.refresh(db_message)
    return db_message


async def get_room_messages(
    db: AsyncSession,
    room_id: int,
    skip: int = 0,
    limit: int = 50
) -> List[Message]:
    """Get messages from a room with pagination."""
    result = await db.execute(
        select(Message)
        .options(selectinload(Message.sender))
        .where(Message.room_id == room_id)
        .order_by(Message.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    messages = result.scalars().all()
    return list(reversed(messages))  # Return in chronological order
