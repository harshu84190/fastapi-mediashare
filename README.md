# 🎬 fastapi-mediashare

> A photo & video sharing REST API built with FastAPI, SQLAlchemy, JWT auth, and ImageKit — with a Streamlit frontend for quick testing.

---

## 🚀 Features

- **User Auth** — Register & login with hashed passwords and JWT tokens
- **Protected Routes** — Upload and delete require a valid token
- **Photo & Video Upload** — Files sent to [ImageKit](https://imagekit.io) CDN, URL stored in DB
- **Global Feed** — Paginated feed of all posts, newest first
- **Delete Post** — Removes both the DB record and the file from ImageKit
- **Streamlit UI** — Quick frontend for testing all endpoints visually

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| API Framework | [FastAPI](https://fastapi.tiangolo.com/) |
| Database | SQLite (via `aiosqlite`) |
| ORM | SQLAlchemy (async) |
| Auth | JWT (`python-jose`) + `pwdlib` (bcrypt) |
| Media Storage | [ImageKit](https://imagekit.io) |
| Frontend | [Streamlit](https://streamlit.io) |
| Package Manager | [uv](https://github.com/astral-sh/uv) |

---

## 📁 Project Structure

```
fastapi-mediashare/
├── app/
│   ├── app.py          # All API routes
│   ├── models.py       # SQLAlchemy DB models
│   ├── schemas.py      # Pydantic request/response schemas
│   ├── database.py     # Async DB engine & session
│   ├── auth.py         # JWT creation & current user dependency
│   ├── auth_utils.py   # OAuth2 scheme setup
│   ├── images.py       # ImageKit upload & delete helpers
│   └── utils.py        # Password hashing & verification
├── frontend.py         # Streamlit UI
├── main.py             # Uvicorn entrypoint
├── pyproject.toml
├── requirements.txt
└── .env                # Secret keys (not committed)
```

---

## ⚙️ Setup

### 1. Clone & install dependencies

```bash
git clone https://github.com/harshu84190/fastapi-mediashare.git
cd fastapi-mediashare
uv sync
```

### 2. Configure environment variables

Create a `.env` file in the root:

```env
SECRET_KEY=your_super_secret_jwt_key

IMAGEKIT_PRIVATE_KEY=your_imagekit_private_key
IMAGEKIT_PUBLIC_KEY=your_imagekit_public_key
IMAGEKIT_URL=https://ik.imagekit.io/your_imagekit_id
```

> Get your ImageKit keys from [imagekit.io/dashboard](https://imagekit.io/dashboard)

### 3. Run the API

```bash
uv run ./main.py
# or
uvicorn app.app:app --reload
```

API will be live at `http://localhost:8000`  
Interactive docs at `http://localhost:8000/docs`

### 4. Run the Streamlit frontend

```bash
streamlit run frontend.py
```

---

## 📡 API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/register` | ❌ | Create a new account |
| `POST` | `/login` | ❌ | Login, returns JWT token |
| `GET` | `/users/me` | ✅ | Get current user info |
| `POST` | `/upload` | ✅ | Upload a photo or video post |
| `GET` | `/feed` | ❌ | Get paginated global feed |
| `DELETE` | `/posts/{post_id}` | ✅ | Delete your post (removes from ImageKit too) |

### Supported file types

- **Images:** `jpg`, `jpeg`, `png`, `gif`, `webp`, `bmp`, `svg`
- **Videos:** `mp4`, `mov`, `avi`, `mkv`, `webm`, `m4v`, `3gp`

---

## 🔐 How Auth Works

1. Register → password is **bcrypt hashed** before storing
2. Login → password verified, server returns a **signed JWT**
3. Protected routes → client sends `Authorization: Bearer <token>` header
4. Server **decodes the JWT**, looks up the user, and injects them into the route

---

## 📝 Notes

- The database file (`test.db`) is auto-created on first startup
- `media_type` is inferred from the file's MIME type — with a fallback to file extension (handles `.mov` and other files browsers don't MIME-type correctly)
- This project was built as a learning exercise following the [Tech With Tim FastAPI tutorial](https://www.youtube.com/watch?v=SR5NYCdzKkc)
