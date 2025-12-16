from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional, List
from app.models import UserStatus, MessageType


# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int
    status: UserStatus
    created_at: datetime

    class Config:
        from_attributes = True


class UserPresence(BaseModel):
    user_id: int
    username: str
    status: UserStatus


# Room Schemas
class RoomBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    is_private: bool = False


class RoomCreate(RoomBase):
    pass


class RoomResponse(RoomBase):
    id: int
    created_by: int
    created_at: datetime
    member_count: Optional[int] = 0

    class Config:
        from_attributes = True


class RoomMemberResponse(BaseModel):
    id: int
    user_id: int
    username: str
    is_admin: bool
    joined_at: datetime
    status: UserStatus

    class Config:
        from_attributes = True


# Message Schemas
class MessageBase(BaseModel):
    content: Optional[str] = None
    message_type: MessageType = MessageType.TEXT


class MessageCreate(MessageBase):
    room_id: int


class MessageResponse(BaseModel):
    id: int
    room_id: int
    sender_id: int
    sender_username: str
    content: Optional[str]
    message_type: MessageType
    file_url: Optional[str]
    file_name: Optional[str]
    file_size: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


# Token Schemas
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None


# WebSocket Schemas
class WSMessage(BaseModel):
    room_id: int
    content: Optional[str] = None
    message_type: MessageType = MessageType.TEXT


class WSMessageResponse(BaseModel):
    type: str  # "message", "user_joined", "user_left", "presence_update"
    data: dict
