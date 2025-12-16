from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import RoomCreate, RoomResponse, RoomMemberResponse
from app.auth import get_current_user
from app.crud import (
    create_room, get_room_by_id, get_rooms, get_user_rooms,
    add_room_member, remove_room_member, get_room_members, is_user_in_room
)
from app.models import User

router = APIRouter(prefix="/rooms", tags=["Rooms"])


@router.post("/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_new_room(
    room: RoomCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new chat room."""
    db_room = await create_room(db, room, current_user.id)
    return RoomResponse(
        id=db_room.id,
        name=db_room.name,
        description=db_room.description,
        is_private=db_room.is_private,
        created_by=db_room.created_by,
        created_at=db_room.created_at,
        member_count=1
    )


@router.get("/", response_model=List[RoomResponse])
async def list_rooms(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all available rooms."""
    rooms = await get_rooms(db, skip, limit)
    return [
        RoomResponse(
            id=room.id,
            name=room.name,
            description=room.description,
            is_private=room.is_private,
            created_by=room.created_by,
            created_at=room.created_at,
            member_count=0  # Can be optimized with a query
        )
        for room in rooms
    ]


@router.get("/my-rooms", response_model=List[RoomResponse])
async def get_my_rooms(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get rooms the current user is a member of."""
    rooms = await get_user_rooms(db, current_user.id)
    return [
        RoomResponse(
            id=room.id,
            name=room.name,
            description=room.description,
            is_private=room.is_private,
            created_by=room.created_by,
            created_at=room.created_at,
            member_count=0
        )
        for room in rooms
    ]


@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(
    room_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get room details."""
    room = await get_room_by_id(db, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    return RoomResponse(
        id=room.id,
        name=room.name,
        description=room.description,
        is_private=room.is_private,
        created_by=room.created_by,
        created_at=room.created_at,
        member_count=0
    )


@router.post("/{room_id}/join")
async def join_room(
    room_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Join a chat room."""
    room = await get_room_by_id(db, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    # Check if already a member
    is_member = await is_user_in_room(db, room_id, current_user.id)
    if is_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already a member of this room"
        )

    await add_room_member(db, room_id, current_user.id)
    return {"message": "Successfully joined room"}


@router.post("/{room_id}/leave")
async def leave_room(
    room_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Leave a chat room."""
    room = await get_room_by_id(db, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    await remove_room_member(db, room_id, current_user.id)
    return {"message": "Successfully left room"}


@router.get("/{room_id}/members", response_model=List[RoomMemberResponse])
async def get_room_member_list(
    room_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all members of a room."""
    # Verify room exists
    room = await get_room_by_id(db, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    # Check if user is a member
    is_member = await is_user_in_room(db, room_id, current_user.id)
    if not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this room"
        )

    members = await get_room_members(db, room_id)
    return [
        RoomMemberResponse(
            id=member.id,
            user_id=member.user.id,
            username=member.user.username,
            is_admin=member.is_admin,
            joined_at=member.joined_at,
            status=member.user.status
        )
        for member in members
    ]
