# ⚡ Quick Start - 5 Minutes

## 🚀 Fastest Way to Get Running

### Step 1️⃣: Open Terminal in the chat-backend folder

```bash
cd chat-backend
```

### Step 2️⃣: Copy Environment Config

```bash
cp .env.example .env
```

**Edit `.env` file** - Only change these if needed:
- `SMTP_USER` = your Gmail
- `SMTP_PASSWORD` = Gmail App Password

### Step 3️⃣: Start with Docker (EASIEST)

```bash
docker-compose up
```

**Wait for these messages:**
```
chat_app | INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ **Done! Open browser:** http://localhost:8000/docs

---

## 🎯 Without Docker (Local Setup)

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt

# Start databases (in separate terminals)
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:15-alpine
docker run -d -p 6379:6379 redis:7-alpine

# Run app
uvicorn app.main:app --reload
```

✅ **Open browser:** http://localhost:8000/docs

---

## 🧪 Test It Now (30 seconds)

In Swagger UI (http://localhost:8000/docs):

1. **Register:** POST /api/v1/auth/register
   ```json
   {"username":"test","email":"test@example.com","password":"Test123!","full_name":"Test User"}
   ```

2. **Login:** POST /api/v1/auth/login
   ```json
   {"username":"test","password":"Test123!"}
   ```

3. **Create Room:** POST /api/v1/rooms/
   - Copy the `access_token` from login response
   - Click "Authorize" button and paste it
   ```json
   {"name":"MyRoom","description":"Test","is_private":false}
   ```

4. **Send Message:** POST /api/v1/messages/text
   ```form-data
   room_id = 1
   content = Hello World!
   ```

✅ **Message appears in database!**

---

## 📍 Key URLs

| Purpose | URL |
|---------|-----|
| API Docs | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

---

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| Port 8000 in use | `lsof -ti:8000 \| xargs kill -9` (Linux/Mac) |
| Database error | Restart: `docker-compose restart db` |
| Import error | Run: `pip install -r requirements.txt` |
| WebSocket fails | Check JWT token in URL parameter |

---

## 📖 Learn More

- Full guide: Read `SETUP_GUIDE.md`
- Full docs: Read `README.md`
- API Examples: See `app/routers/`

---

## 🎉 You're Ready!

Now explore:
- Create users
- Join chat rooms
- Send messages
- Upload files
- Test WebSocket real-time chat

Happy coding! 🚀
