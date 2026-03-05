# Task 2 – Arithmetic Operation API with JWT Authentication

# Arithmetic API

A lightweight REST API built with Django that lets authenticated users perform basic arithmetic operations. Users must register and log in to receive a JWT token before accessing any calculation endpoint.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Django | Web framework |
| Django REST Framework | API development |
| djangorestframework-simplejwt | JWT authentication |
| SQLite | Database |
| python-dotenv | Environment variable management |

---

## Project Structure
```

task2/
├── arithmetic/          ← Django project config 
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── calculator/          ← App folder
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── apps.py
│   └── tests.py
├── venv/
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3
└── .env

```
---

## Getting Started

Follow these steps to get the project running on your local machine.

### 1. Clone the repository
```bash
git clone <repo-url>
cd arithmetic
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the root directory:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
```

> Never commit your `.env` file. It is already added to `.gitignore`.

### 5. Apply migrations
```bash
python manage.py migrate
```

### 6. Start the development server
```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000`

---

## Environment Variables

| Variable | Description | Example |
|---|---|---|
| `SECRET_KEY` | Django secret key | `django-insecure-xxxx` |
| `DEBUG` | Enable debug mode | `True` |

---

## API Reference

### Base URL
```
http://127.0.0.1:8000
```

### Authentication Endpoints

These endpoints are public and do not require a token.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/register/` | Create a new user account |
| `POST` | `/api/login/` | Login and receive JWT tokens |
| `POST` | `/api/logout/` | Logout and invalidate refresh token |
| `POST` | `/api/token/refresh/` | Get a new access token |

---

## How Authentication Works

This API uses **JWT (JSON Web Token)** to protect its endpoints.

1. **Register** a new account
2. **Login** with your credentials to receive an `access` token and a `refresh` token
3. **Include the access token** in the `Authorization` header for all protected requests
4. When the access token expires, use the **refresh token** to get a new one

```
Authorization: Bearer <your_access_token>
```

| Token | Lifetime |
|---|---|
| Access token | 1 hour |
| Refresh token | 1 day |

---

## Register

Creates a new user account.

**POST** `/api/register/`

**Request Body:**
```json
{
    "username": "john",
    "password": "John@123",
    "confirm_password": "John@123"
}
```

**Success Response `201 Created`:**
```json
{
    "message": "User registered successfully."
}
```

### Password Requirements

Your password must meet all of the following rules:

| Rule | Requirement |
|---|---|
| Length | Between 8 and 20 characters |
| Uppercase letter | At least one (A-Z) |
| Lowercase letter | At least one (a-z) |
| Number | At least one (0-9) |
| Special character | At least one (`!@#$%^&*` etc.) |

**Example of a valid password:** `John@123`

---

## Login

Authenticate with your credentials and receive JWT tokens.

**POST** `/api/login/`

**Request Body:**
```json
{
    "username": "john",
    "password": "John@123"
}
```

**Success Response `200 OK`:**
```json
{
    "username": "john",
    "access": "<access_token>",
    "refresh": "<refresh_token>"
}
```

> Copy the `access` token and use it in the `Authorization` header for all protected requests.

---

## Logout

Invalidates the refresh token so it cannot be used again.

**POST** `/api/logout/`

**Header:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
    "refresh": "<refresh_token>"
}
```

**Success Response `200 OK`:**
```json
{
    "message": "Logged out successfully."
}
```

---

## Refresh Token

Get a new access token when the current one expires.

**POST** `/api/token/refresh/`

**Request Body:**
```json
{
    "refresh": "<refresh_token>"
}
```

**Success Response `200 OK`:**
```json
{
    "access": "<new_access_token>"
}
```

## Arithmetic Operations

All arithmetic endpoints are protected and require a valid JWT access token.

**Header required for all requests:**
```
Authorization: Bearer <access_token>
```

### Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/add/?a=10&b=5` | Addition |
| `GET` | `/api/subtract/?a=10&b=3` | Subtraction |
| `GET` | `/api/multiply/?a=4&b=5` | Multiplication |
| `GET` | `/api/divide/?a=10&b=4` | Division |

---

### Addition

**GET** `/api/add/?a=10&b=5`

**Response `200 OK`:**
```json
{
    "a": 10.0,
    "b": 5.0,
    "result": 15.0
}
```

---

### Subtraction

**GET** `/api/subtract/?a=10&b=3`

**Response `200 OK`:**
```json
{
    "a": 10.0,
    "b": 3.0,
    "result": 7.0
}
```

---

### Multiplication

**GET** `/api/multiply/?a=4&b=5`

**Response `200 OK`:**
```json
{
    "a": 4.0,
    "b": 5.0,
    "result": 20.0
}
```

---

### Division

**GET** `/api/divide/?a=10&b=4`

**Response `200 OK`:**
```json
{
    "a": 10.0,
    "b": 4.0,
    "result": 2.5
}
```

> Division by zero returns a `400 Bad Request` error.

---

## Run Tests
```bash
python manage.py test calculator
```