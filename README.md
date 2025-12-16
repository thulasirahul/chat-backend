# Real-Time Chat Backend - FastAPI

A production-ready, fully asynchronous backend chat application built with FastAPI, supporting real-time multi-room chat via WebSockets, JWT authentication, file uploads (images, videos, audio, documents), and email notifications.

## Features

✅ **Real-time WebSocket Communication** - Multi-room chat with instant message delivery  
✅ **JWT Authentication** - Secure token-based auth with access & refresh tokens  
✅ **Multi-room Support** - Create, join, and manage multiple chat rooms  
✅ **File Uploads** - Support for images, videos, audio files, and documents  
✅ **User Presence Tracking** - Online/offline status for each user  
✅ **Email Notifications** - Real-time email alerts for new messages  
✅ **Message History** - Persistent storage with pagination  
✅ **Async Database** - PostgreSQL with SQLAlchemy async ORM  
✅ **Redis Pub/Sub** - Scalable WebSocket message broadcasting  
✅ **Docker Support** - Containerized deployment with docker-compose  

## Tech Stack

- **FastAPI** - Modern async web framework
- **PostgreSQL** - Relational database with asyncpg driver
- **SQLAlchemy 2.0** - Async ORM
- **Redis** - Pub/sub for WebSocket scaling
- **JWT** - Secure authentication
- **aiofiles** - Async file I/O
- **aiosmtplib** - Async email sending
- **Pydantic** - Data validation and settings management
- **Uvicorn** - ASGI server

## Quick Start

### Option 1: Docker (Recommended)

```bash
# Copy .env.example to .env and update configuration
cp .env.example .env

# Start all services
docker-compose up -d
```

Access at: http://localhost:8000/docs

### Option 2: Local Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL and Redis
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:15-alpine
docker run -d -p 6379:6379 redis:7-alpine

# Run application
uvicorn app.main:app --reload
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens
- `GET /api/v1/auth/me` - Get current user

### Rooms
- `POST /api/v1/rooms/` - Create room
- `GET /api/v1/rooms/` - List all rooms
- `GET /api/v1/rooms/my-rooms` - Get user's rooms
- `POST /api/v1/rooms/{room_id}/join` - Join room
- `POST /api/v1/rooms/{room_id}/leave` - Leave room

### Messages
- `GET /api/v1/messages/room/{room_id}` - Get message history
- `POST /api/v1/messages/text` - Send text message
- `POST /api/v1/messages/upload` - Upload file

### WebSocket
- `ws://localhost:8000/ws/{room_id}?token=YOUR_JWT_TOKEN` - Real-time chat

## Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
chat-backend/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── auth.py
│   ├── crud.py
│   ├── websocket_manager.py
│   ├── email_utils.py
│   ├── file_manager.py
│   ├── utils.py
│   └── routers/
│       ├── auth_routes.py
│       ├── user_routes.py
│       ├── room_routes.py
│       ├── message_routes.py
│       └── websocket_routes.py
├── uploads/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Security

✅ JWT token authentication  
✅ Password hashing with bcrypt  
✅ File type & size validation  
✅ CORS configuration  
✅ Environment-based secrets  
✅ WebSocket token verification  

## License

MIT License - Built for production use and SDE portfolios.
