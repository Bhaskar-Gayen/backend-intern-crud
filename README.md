# Backend Intern CRUD API

A modern, async FastAPI-based REST API for a blog-like application with JWT authentication, posts management, likes, and comments system. Built with PostgreSQL, SQLAlchemy ORM, and follows clean architecture principles.

## Features

- **JWT Authentication** with HTTPBearer security
- **Async PostgreSQL** database with SQLAlchemy ORM
- **Complete CRUD operations** for posts
- **Like/Unlike system** with duplicate prevention
- **Comments system** for posts
- **User authentication** and authorization
- **Pagination support** for posts listing
- **Owner-only permissions** for post editing/deletion
- **Auto-generated API documentation** with Swagger UI
- **Environment-based configuration** with Pydantic Settings
- **Database migrations** with Alembic
- **Clean architecture** with separation of concerns

##  API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user (returns JWT token)

### Posts (All Protected)
- `POST /api/posts` - Create new post
- `GET /api/posts` - Get all posts (paginated)
- `GET /api/posts/{id}` - Get post by ID
- `PUT /api/posts/{id}` - Update post (owner only)
- `DELETE /api/posts/{id}` - Delete post (owner only)

### Likes (Protected)
- `POST /api/posts/{id}/like` - Toggle like/unlike on post

### Comments (Protected)
- `POST /api/posts/{id}/comments` - Add comment to post
- `GET /api/posts/{id}/comments` - Get all comments for post

### Utility
- `GET /` - API welcome message
- `GET /health` - Health check endpoint
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation

##  Tech Stack

- **Framework**: FastAPI 0.104.1
- **Database**: PostgreSQL with AsyncPG driver
- **ORM**: SQLAlchemy 2.0 (Async)
- **Authentication**: JWT with python-jose
- **Password Hashing**: Passlib with bcrypt
- **Validation**: Pydantic v2
- **Migrations**: Alembic
- **Server**: Uvicorn with auto-reload

# BlogPost

## Project Structure

```text
BlogPost/
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI app setup
│   ├── config.py              # Environment configuration
│   ├── database.py            # Database setup and session management
│   ├── auth.py                # JWT authentication utilities
│   ├── dependencies.py        # FastAPI dependencies (JWT protection)
│   │
│   ├── models/                # SQLAlchemy database models
│   │   ├── __init__.py
│   │   └── models.py
│   │
│   ├── routers/               # API endpoints layer
│   │   ├── __init__.py
│   │   ├── auth.py            # Authentication endpoints
│   │   ├── posts.py           # Post CRUD endpoints
│   │   ├── comments.py        # Comment endpoints
│   │   └── likes.py           # Like endpoints
│   │
│   ├── schemas/               # Pydantic schemas for request/response
│   │   ├── __init__.py
│   │   └── schemas.py
│   │
│   └── services/              # Business logic layer
│       ├── __init__.py
│       ├── post_services.py   # Post services
│       ├── comments_service.py# Comment services
│       └── like_service.py    # Like services
│
├── requirements.txt           # Python dependencies
└── README.md                  # Project documentation


## 🔧 Installation & Setup

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- venv

### 1. Clone Repository

```bash
git clone <repository-url>
cd Assignment1/BlogPost
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```


### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
# Database Configuration
DATABASE_URL=postgresql+asyncpg://your_username:your_password@localhost:5432/backend_intern_crud
DATABASE_URL_SYNC=postgresql://your_username:your_password@localhost:5432/backend_intern_crud

# JWT Configuration
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# App Configuration
APP_NAME=Backend Intern CRUD API
APP_VERSION=1.0.0
DEBUG=True

# CORS Configuration
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:8080", "*"]
```

`

### 6. Run the Application

```bash
cd src
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

##  Testing the API

### 1. Using FastAPI Interactive Docs

1. Navigate to http://localhost:8000/docs
2. Register a new user via `POST /api/auth/register`
3. Login via `POST /api/auth/login` to get JWT token
4. Click "Authorize" button and enter your JWT token
5. Test protected endpoints

### 2. Using cURL

#### Register User
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
     -H "Content-Type: application/json" \
     -d '{
       "username": "testuser",
       "password": "testpassword123"
     }'
```

#### Login User
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=testuser&password=testpassword123"
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

#### Create Post (Protected)
```bash
curl -X POST "http://localhost:8000/api/posts" \
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "My First Post",
       "content": "This is the content of my first post!"
     }'
```

#### Get All Posts (Protected)
```bash
curl -X GET "http://localhost:8000/api/posts?skip=0&limit=10" \
     -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

#### Like a Post (Protected)
```bash
curl -X POST "http://localhost:8000/api/posts/1/like" \
     -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

#### Add Comment (Protected)
```bash
curl -X POST "http://localhost:8000/api/posts/1/comments" \
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "content": "Great post! Thanks for sharing."
     }'
```



## 🗄️ Database Schema

### Users Table
- `id` (Primary Key)
- `username` (Unique)
- `password_hash`
- `created_at`

### Posts Table
- `id` (Primary Key)
- `title`
- `content`
- `user_id` (Foreign Key → Users)
- `created_at`
- `updated_at`

### Comments Table
- `id` (Primary Key)
- `content`
- `post_id` (Foreign Key → Posts)
- `user_id` (Foreign Key → Users)
- `created_at`

### Likes Table
- `id` (Primary Key)
- `post_id` (Foreign Key → Posts)
- `user_id` (Foreign Key → Users)
- `created_at`
- **Unique Constraint**: (post_id, user_id) - Prevents duplicate likes

## 🔐 Authentication Flow

1. **User Registration**: `POST /api/auth/register`
   - Creates user with hashed password
   - Returns user information

2. **User Login**: `POST /api/auth/login`
   - Validates credentials
   - Returns JWT access token

3. **Protected Requests**:
   - Include `Authorization: Bearer <token>` header
   - Token is validated on each request
   - User information is available in endpoints

4. **Token Expiration**:
   - Tokens expire after configured time (default: 30 minutes)
   - Users need to re-login for new token


## 📚 API Response Examples

### Successful Post Creation
```json
{
  "id": 1,
  "title": "My First Post",
  "content": "This is the content of my post",
  "user_id": 1,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": null,
  "author": {
    "id": 1,
    "username": "testuser",
    "created_at": "2024-01-15T09:00:00Z"
  },
  "likes_count": 0,
  "comments_count": 0
}
```

### Like Toggle Response
```json
{
  "liked": true,
  "likes_count": 5,
  "message": "Post liked successfully"
}
```

### Comments List Response
```json
{
  "comments": [
    {
      "id": 1,
      "content": "Great post!",
      "post_id": 1,
      "user_id": 2,
      "created_at": "2024-01-15T11:00:00Z",
      "author": {
        "id": 2,
        "username": "commenter",
        "created_at": "2024-01-15T10:00:00Z"
      }
    }
  ],
  "total": 1,
  "post_id": 1
}
```