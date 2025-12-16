# 🚀 Chat Backend - VS Code Setup Guide

## ✅ Step 1: Download & Extract the Folder

Your **chat-backend** folder is ready with all the code files. Download it and extract it on your computer.

---

## 📂 Step 2: Open in VS Code

1. Open **VS Code**
2. Go to **File → Open Folder**
3. Select the **chat-backend** folder
4. Click **Open**

---

## ⚙️ Step 3: Configure Environment Variables

1. In VS Code, you'll see a file named `.env.example`
2. **Right-click** on it and select **Copy**
3. **Right-click** in the Explorer and select **Paste**
4. Rename the pasted file from `.env.example copy` to `.env`
5. **Edit the `.env` file** with your actual credentials:
   - Change `SMTP_USER` and `SMTP_PASSWORD` to your email credentials
   - If using Gmail, generate an [App Password](https://myaccount.google.com/apppasswords)
   - Update `SECRET_KEY` with a random secure string (min 32 characters)
   - Keep other settings as default for local development

---

## 🐍 Step 4: Create Python Virtual Environment

Open the **Terminal** in VS Code:
1. Press **Ctrl + `** (backtick) to open terminal
2. Run the following commands:

### For Linux/Mac:
```bash
python3 -m venv venv
source venv/bin/activate
```

### For Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

You should see **(venv)** appear at the beginning of your terminal line.

---

## 📦 Step 5: Install Dependencies

With the virtual environment activated, run:

```bash
pip install -r requirements.txt
```

This will install all required Python packages. Wait for it to complete.

---

## 🐳 Step 6: Option A - Using Docker (Recommended)

### Prerequisites:
- Install [Docker Desktop](https://www.docker.com/products/docker-desktop)

### Run:
```bash
docker-compose up -d
```

This starts PostgreSQL, Redis, and the FastAPI server automatically.

**Access the application:**
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

---

## 🔧 Step 6: Option B - Local Development (Without Docker)

### Start PostgreSQL in Docker:
```bash
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:15-alpine
```

### Start Redis in Docker:
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

### Run the FastAPI Application:
```bash
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

---

## 📝 Step 7: Access the Application

1. Open your browser and go to: **http://localhost:8000/docs**
2. You'll see the **Swagger UI** with all API endpoints
3. Try the endpoints:
   - **POST /api/v1/auth/register** - Create a new user
   - **POST /api/v1/auth/login** - Login and get JWT token
   - **POST /api/v1/rooms/** - Create a chat room

---

## 🧪 Step 8: Test the Endpoints

### Register a User:
1. Click **POST /api/v1/auth/register**
2. Click **Try it out**
3. Enter JSON:
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123",
  "full_name": "John Doe"
}
```
4. Click **Execute**

### Login:
1. Click **POST /api/v1/auth/login**
2. Click **Try it out**
3. Enter:
```json
{
  "username": "john_doe",
  "password": "SecurePass123"
}
```
4. Copy the **access_token** from the response

### Create a Room:
1. Click **POST /api/v1/rooms/**
2. Click **Try it out**
3. Click the **Authorization** button (top right)
4. Paste the access_token you got
5. Enter room data:
```json
{
  "name": "General Chat",
  "description": "Main discussion room",
  "is_private": false
}
```
6. Click **Execute**

---

## 🔌 Step 9: Test WebSocket Connection (Real-Time Chat)

Use **Postman** or **WebSocket Client** browser extension:

1. Get your JWT token from login
2. Connect to: `ws://localhost:8000/ws/1?token=YOUR_JWT_TOKEN`
3. Send a message:
```json
{
  "message_type": "text",
  "content": "Hello from WebSocket!"
}
```

---

## 📂 Project Structure Explanation

```
chat-backend/
├── app/                      # Main application code
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration & environment settings
│   ├── models.py            # Database models (User, Room, Message)
│   ├── schemas.py           # Pydantic validation schemas
│   ├── database.py          # Database connection setup
│   ├── auth.py              # JWT authentication logic
│   ├── crud.py              # Database operations
│   ├── websocket_manager.py # WebSocket connection manager
│   ├── email_utils.py       # Email notification sender
│   ├── file_manager.py      # File upload & storage handler
│   ├── utils.py             # Helper functions
│   └── routers/             # API endpoint modules
│       ├── auth_routes.py   # Login/Register endpoints
│       ├── user_routes.py   # User profile endpoints
│       ├── room_routes.py   # Room management endpoints
│       ├── message_routes.py # Message endpoints
│       └── websocket_routes.py # WebSocket endpoint
│
├── uploads/                 # Stores uploaded files
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Multi-container setup
├── .env.example           # Environment variables template
├── .env                   # Your actual config (create this)
└── README.md              # Full documentation
```

---

## 🛠️ Common Commands

### Stop the Application:
- **Local:** Press **Ctrl + C** in terminal
- **Docker:** `docker-compose down`

### View Logs:
```bash
docker-compose logs -f app
```

### Restart Services:
```bash
docker-compose restart
```

### Access PostgreSQL:
```bash
docker exec -it chat_db psql -U postgres -d chatdb
```

### Access Redis:
```bash
docker exec -it chat_redis redis-cli
```

---

## ❓ Troubleshooting

### Port Already in Use:
```bash
# Linux/Mac - Find and kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Database Connection Error:
- Ensure PostgreSQL is running
- Check `.env` DATABASE_URL is correct
- Try: `docker-compose restart db`

### Module Import Errors:
- Ensure virtual environment is activated: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### WebSocket Connection Failed:
- Verify JWT token is valid
- Check user is a member of the room
- Ensure Redis is running

---

## 📚 Next Steps

1. **Test all API endpoints** in Swagger UI
2. **Create users and rooms** for testing
3. **Test WebSocket** with a WebSocket client
4. **Review the code** to understand the architecture
5. **Modify endpoints** as needed for your use case

---

## 🎓 Learning Resources

- **FastAPI Docs:** https://fastapi.tiangolo.com
- **SQLAlchemy Async:** https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html
- **WebSocket Guide:** https://fastapi.tiangolo.com/advanced/websockets/
- **JWT Auth:** https://python-jose.readthedocs.io

---

## ✨ You're All Set!

Your real-time chat backend is now ready to use. Start building amazing features! 🚀

