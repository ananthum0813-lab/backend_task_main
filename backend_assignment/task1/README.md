# Task 1 — Backend API

A Django REST API that covers three things: user authentication with JWT, a task management CRUD API, and a file upload and download system. Everything is protected with JWT tokens so only authenticated users can access the endpoints.

---

## Project Structure

```
task1/
├── api/                        # All the API logic lives here
│   ├── migrations/
│   ├── models.py               # Task and UploadedFile models
│   ├── serializers.py          # Validation and data formatting
│   ├── views.py                # All endpoint logic
│   ├── urls.py                 # API route definitions
│   ├── admin.py
│   ├── apps.py
│   └── tests.py                # Unit tests (23 tests)
├── backend_core/               # Django project configuration
│   ├── settings.py             # JWT config, file limits, database
│   ├── urls.py                 # Root URL — connects api.urls
│   ├── asgi.py
│   └── wsgi.py
├── media/                      # Uploaded files are stored here
├── manage.py
├── requirements.txt            # All dependencies
├── db.sqlite3
└── .env                        # Secret keys — never push this to git
```

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Django | Web framework |
| Django REST Framework | Building REST APIs |
| SimpleJWT | JWT token authentication |
| SQLite | Database |
| Python | Language |

---

## Getting Started

**1. Clone the repo and go into the project folder**
```bash
git clone <repo-url>
cd task1
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run migrations**
```bash
python manage.py migrate
```

**5. Start the server**
```bash
python manage.py runserver
```

The API will be running at `http://localhost:8000`

---

## API Endpoints

### Authentication

| Method | Endpoint | Auth Required | What it does |
|---|---|---|---|
| POST | `/api/auth/register/` | No | Create a new account |
| POST | `/api/auth/login/` | No | Login and get tokens |
| POST | `/api/auth/refresh/` | No | Get a new access token |
| POST | `/api/auth/logout/` | Yes | Logout and invalidate token |

**Register**
```json
POST /api/auth/register/
{
    "username": "john",
    "email": "john@example.com",
    "password": "Test@1234",
    "confirm_password": "Test@1234"
}
```

Password rules:
- Minimum 8 characters, maximum 20
- At least one letter
- At least one number
- At least one special character `!@#$%^&*`

**Login**
```json
POST /api/auth/login/
{
    "username": "john",
    "password": "Test@1234"
}
```

**Refresh Token**
```json
POST /api/auth/refresh/
{
    "refresh": "<your_refresh_token>"
}
```

**Logout**
```json
POST /api/auth/logout/
Authorization: Bearer <access_token>

{
    "refresh": "<your_refresh_token>"
}
```

---

### Task Management (CRUD)

All task endpoints need `Authorization: Bearer <access_token>` in the header.

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/api/tasks/` | Get all your tasks |
| POST | `/api/tasks/` | Create a new task |
| GET | `/api/tasks/<id>/` | Get a single task |
| PUT | `/api/tasks/<id>/` | Update a task |
| DELETE | `/api/tasks/<id>/` | Delete a task |

**Create a Task**
```json
POST /api/tasks/
{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "completed": false
}
```

---

### File Management

All file endpoints need `Authorization: Bearer <access_token>` in the header.

| Method | Endpoint | What it does |
|---|---|---|
| POST | `/api/files/` | Upload a file |
| GET | `/api/files/` | List your uploaded files |
| GET | `/api/files/<id>/download/` | Download a file |
| DELETE | `/api/files/<id>/` | Delete a file |

**Upload a File**
```
POST /api/files/
Content-Type: multipart/form-data

file: <your_file>
```

File rules:
- Max size: **5 MB**
- Allowed types: `image/jpeg`, `image/png`, `application/pdf`, `text/plain`

**Downloading a file** — use Postman and click **Send and Download** with the Authorization header set. Browser links won't work because they can't send JWT tokens.

---

## How to Test in Postman

1. Register or Login to get your access token
2. Copy the `access` token from the response
3. In Postman go to **Headers** and add:
   ```
   Key: Authorization
   Value: Bearer <paste_token_here>
   ```
4. Make your request

For file downloads — click the arrow next to **Send** and choose **Send and Download**

---

## Running Tests

```bash
python manage.py test api
```

The tests cover serializer validation and model behavior in isolation — 23 unit tests in total.

---

## Security

- All endpoints except register and login require a valid JWT token
- Passwords are hashed using Django's built-in hashing — never stored as plain text
- Refresh tokens are blacklisted on logout so they can't be reused
- File downloads are protected — you can only download your own files
- Files are validated for type and size before being saved

---

## Environment Variables

Create a `.env` file in the root directory:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
```

> Make sure `.env` is in your `.gitignore` — never push secret keys to git.