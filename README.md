# ✅ FastAPI Full-Stack Todo App

A full-stack todo application built with **Python**, **FastAPI**, **SQLAlchemy**, **Pydantic**, **Jinja2**, and **JWT authentication**. It supports PostgreSQL and MySQL databases and combines server-rendered browser pages with JSON API endpoints.

The application provides account registration and login, bcrypt password hashing, JWT-based authentication, per-user todo lists, todo creation, editing, completion, and deletion. Browser pages are rendered with Jinja2 templates and Bootstrap, while JavaScript uses Fetch API requests for todo and authentication actions.

- **Source code:** [github.com/sanjay-karmakar/python-fastapi-todo-fullstack](https://github.com/sanjay-karmakar/python-fastapi-todo-fullstack)
- **Live site:** Not currently configured

---

## 🚀 Technologies Used

| Area | Technology |
| --- | --- |
| Backend | Python 3.10+, FastAPI |
| Server | Uvicorn / FastAPI CLI |
| Database | PostgreSQL or MySQL |
| ORM | SQLAlchemy 2.x |
| Validation | Pydantic |
| Authentication | JWT (`python-jose`), OAuth2 password form |
| Password hashing | Passlib, bcrypt |
| Frontend | HTML5, CSS3, Bootstrap, Jinja2 |
| UI interactions | JavaScript Fetch API |
| Configuration | python-dotenv |
| Database drivers | psycopg (PostgreSQL), PyMySQL (MySQL) |
| Migrations | Alembic |
| Testing | pytest, FastAPI TestClient |

---

## ✨ Key Functionality

- **User Registration**
  - Creates a user with first name, last name, email, username, password, optional phone number, and optional role.
  - Passwords are hashed with bcrypt before being stored.
- **Authentication**
  - Login accepts an OAuth2 username/password form.
  - A signed JWT is created with a 120-minute expiration.
  - Browser login stores the JWT in an `access_token` cookie.
- **Todo Management**
  - Adds todos with title, description, priority, and completion state.
  - Lists todos belonging to the authenticated user.
  - Edits existing todos and marks them complete.
  - Deletes completed todos from the browser interface.
- **Priority Levels**
  - Todo priority is validated from `1` to `5`.
- **Server-Rendered Pages**
  - Login, registration, todo list, add todo, and edit todo pages use Jinja2 templates.
- **JSON API**
  - Exposes user creation, JWT login, todo CRUD, and read endpoints.
- **Database Support**
  - Uses PostgreSQL by default.
  - Can use MySQL by changing `DB_TYPE` and installing `pymysql`.
- **Database Migrations**
  - Alembic is configured to use the application's `DATABASE_URL`.
- **Tests**
  - pytest integration tests cover todo read, create, update, delete, and not-found behavior.

---

## 🏗️ Application Architecture

```text
Browser / API Client
        |
        v
FastAPI application (app/main.py)
        |-- Jinja2 templates and static assets
        |-- Authentication routes
        |-- Todo browser pages
        |-- Todo JSON endpoints
        |-- JWT and bcrypt helpers
        |
        v
SQLAlchemy ORM
        |
        v
PostgreSQL or MySQL database
```

`app/main.py` creates the FastAPI application, mounts static files, renders templates, registers authentication and todo routers, and redirects `/` to `/todos/all-todos`.

On startup, `Base.metadata.create_all(engine)` creates missing tables defined in `app/models.py`. Alembic remains available for schema evolution and existing databases.

---

## 📂 Project Structure

```text
python-fastapi-todo-fullstack/
|-- app/
|   |-- routers/
|   |   |-- auth.py            # Registration, login, JWT, and current-user helpers
|   |   `-- todos.py           # Todo browser pages and CRUD endpoints
|   |-- static/
|   |   |-- assets/            # Static image assets
|   |   |-- css/               # Bootstrap and custom styles
|   |   `-- js/                # Bootstrap, jQuery, Popper, and custom behavior
|   |-- templates/
|   |   |-- auth/              # Login and registration pages
|   |   |-- includes/          # Navbar partial
|   |   `-- todos/             # Todo list, add, and edit pages
|   |-- test/
|   |   |-- utils.py           # Test database, dependency overrides, and fixtures
|   |   `-- test_todos.py      # Todo endpoint integration tests
|   |-- database.py            # Environment-based database engine and session
|   |-- main.py                # FastAPI app, templates, static files, and routers
|   |-- models.py              # Users and Todos SQLAlchemy models
|   `-- schemas.py             # Pydantic request validation schemas
|-- alembic/
|   |-- versions/              # Alembic migration revisions
|   |-- env.py                 # Alembic environment using DATABASE_URL
|   `-- script.py.mako
|-- alembic.ini                # Alembic configuration
|-- requirements.txt           # Python dependencies
|-- screenshots/               # Application screenshots
|-- .gitignore
`-- README.md
```

---

## 🗄️ Database Models

### User

- `id`
- `first_name`
- `last_name`
- `email` (`unique`)
- `username`
- `password` (bcrypt hash)
- `phone_number`
- `is_active`
- `role`

### Todo

- `id`
- `title` (`unique`)
- `description`
- `priority` (`1` to `5`)
- `complete`
- `user_id` (foreign key to `users.id`)

The todo table uses `user_id` to associate todos with users. Browser todo pages filter by the authenticated user's ID.

---

## 📸 Screenshots

![Registration Page](screenshots/home.png)
![Login Page](screenshots/authentication.png)
![Todo List](screenshots/todo-list.png)
![Add Todo](screenshots/add-todo.png)
![Edit Todo](screenshots/edit-todo.png)

---

## 🚫 `.gitignore`

The project excludes sensitive and generated files from version control, including:

- `.env` and environment-specific configuration
- Python caches and compiled files
- Virtual environments
- pytest caches and coverage output
- Build, distribution, and packaging artifacts
- IDE settings and local runtime files

Ensure the following remain excluded:

```text
.env
.venv/
venv/
__pycache__/
*.py[codz]
.pytest_cache/
.coverage
.idea/
.vscode/
```

---

## 🛠️ Local Setup

### 📋 Prerequisites

- Python 3.10 or newer
- PostgreSQL or MySQL
- Git
- A Python virtual environment

PostgreSQL support is included in `requirements.txt`. MySQL support requires `pymysql`, which is not currently listed in the requirements file.

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/sanjay-karmakar/python-fastapi-todo-fullstack.git
cd python-fastapi-todo-fullstack
```

### 2️⃣ Create and Activate a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3️⃣ Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For MySQL:

```bash
python -m pip install pymysql
```

### 4️⃣ Create the Database

PostgreSQL:

```sql
CREATE DATABASE fastapi_todo_fullstack;
```

MySQL:

```sql
CREATE DATABASE fastapi_todo_fullstack
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

The database name can be changed in `.env`.

### 5️⃣ Configure Environment Variables

Create a `.env` file in the repository root.

PostgreSQL example:

```env
DB_TYPE=postgres
DB_USER=postgres
DB_PASS=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=fastapi_todo_fullstack

SECRET_KEY=replace_with_a_long_random_secret
ALGORITHM=HS256
```

MySQL example:

```env
DB_TYPE=mysql
DB_USER=root
DB_PASS=your_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=fastapi_todo_fullstack

SECRET_KEY=replace_with_a_long_random_secret
ALGORITHM=HS256
```

`DB_TYPE` defaults to `postgres`. PostgreSQL defaults to port `5432`; MySQL defaults to port `3306`.

Generate a JWT secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit `.env`, database passwords, or real JWT secrets.

### 6️⃣ Run the Development Server

From the repository root:

```bash
fastapi dev app/main.py
```

Or:

```bash
uvicorn app.main:app --reload
```

Open:

- [http://127.0.0.1:8000/auth/login](http://127.0.0.1:8000/auth/login)
- [http://127.0.0.1:8000/auth/registration](http://127.0.0.1:8000/auth/registration)
- [http://127.0.0.1:8000/todos/all-todos](http://127.0.0.1:8000/todos/all-todos)
- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

The root route redirects to `/todos/all-todos`. Unauthenticated users are redirected to `/auth/login`.

---

## 🔐 Authentication Flow

1. Register at `/auth/registration`.
2. `POST /auth/create-user` validates the request and hashes the password.
3. Login at `/auth/login`.
4. `POST /auth/token` verifies the username and password.
5. The server returns a JWT with a 120-minute expiration.
6. Browser JavaScript stores the token in the `access_token` cookie.
7. Todo pages validate the cookie JWT and load only todos belonging to the authenticated user.
8. Todo create, update, and delete JavaScript requests send the cookie token as a Bearer token.

---

## 🧭 Main Routes

### Browser Pages

| Method | Route | Description |
| --- | --- | --- |
| `GET` | `/` | Redirects to the todo list |
| `GET` | `/auth/login` | Login page |
| `GET` | `/auth/registration` | Registration page |
| `GET` | `/todos/all-todos` | Authenticated user's todo list |
| `GET` | `/todos/add-todo` | Add todo page |
| `GET` | `/todos/edit-todo/{todo_id}` | Edit todo page |

### JSON/API Routes

| Method | Route | Authentication | Description |
| --- | --- | --- | --- |
| `GET` | `/auth/` | None | Lists users |
| `POST` | `/auth/create-user` | None | Creates a user |
| `POST` | `/auth/token` | OAuth2 form credentials | Returns a JWT |
| `GET` | `/todos/` | None | Lists all todos |
| `POST` | `/todos/create-todo` | Bearer JWT | Creates a todo for the current user |
| `GET` | `/todos/{todo_id}` | None | Gets a todo by ID |
| `PUT` | `/todos/update-todo/{todo_id}` | Bearer JWT | Updates a todo owned by the current user |
| `DELETE` | `/todos/delete-todo/{todo_id}` | None in endpoint | Deletes a todo by ID |

The current API exposes unrestricted `GET /auth/`, `GET /todos/`, and `GET /todos/{todo_id}` routes. The delete endpoint does not currently use the current-user dependency, even though browser JavaScript sends a Bearer token.

---

## 🔄 Core Workflows

### 👤 Registration and Login

Registration validates request fields, hashes the password, and stores the user. Login verifies the username and password, creates a signed JWT, and returns it to browser JavaScript.

### ✅ Todo Creation

The add-todo page sends a JSON request to `/todos/create-todo`. The endpoint requires a valid JWT, validates the Pydantic request body, associates the todo with the current user's ID, and commits it to the database.

### ✏️ Todo Editing

The edit-todo page loads a todo owned by the current user. The browser sends an update request to `/todos/update-todo/{todo_id}`. The endpoint verifies todo ownership before updating title, description, priority, and completion state.

### 🗑️ Todo Deletion

The browser interface shows a delete button only for completed todos. JavaScript sends a DELETE request and redirects back to the todo list after success.

---

## 🗄️ Database Migrations

Alembic is configured to use `DATABASE_URL` from `app/database.py`, so migrations follow the same `.env` database settings as the application.

Create a new revision:

```bash
alembic revision --autogenerate -m "describe the change"
```

Apply migrations:

```bash
alembic upgrade head
```

Downgrade one revision:

```bash
alembic downgrade -1
```

The existing revision `52f57defaf4e` adds `phone_number` to an existing `users` table. A fresh database created by `create_all` already includes that column.

---

## 🧪 Tests

The pytest suite currently targets todo endpoint behavior and uses a separate PostgreSQL test database named `fastapi_todo_fullstack_test`.

The test setup:

- Uses database credentials from `.env`
- Uses PostgreSQL by default
- Creates tables through SQLAlchemy
- Overrides the database session dependency
- Overrides the current-user dependency
- Uses PostgreSQL-specific sequence reset SQL

Create the test database:

```sql
CREATE DATABASE fastapi_todo_fullstack_test;
```

Run tests from the repository root:

```bash
python -m pytest app/test
```

If `main` cannot be imported, add the app directory to Python's module path:

```powershell
$env:PYTHONPATH = "app;."
python -m pytest app/test
```

MySQL test execution requires adapting the PostgreSQL sequence reset SQL in `app/test/utils.py`.

---

## 🌐 Production Deployment

No production deployment configuration is included. For a deployment:

1. Configure all environment variables on the hosting platform.
2. Use a production PostgreSQL or MySQL database.
3. Generate and set a strong `SECRET_KEY`.
4. Set `ALGORITHM=HS256` or a supported algorithm used by the application.
5. Install `pymysql` if MySQL is selected.
6. Run the app with Uvicorn or a production ASGI server behind an HTTPS-enabled reverse proxy.
7. Restrict database and application credentials to the deployment environment.
8. Harden JWT cookies with `Secure`, `HttpOnly`, and appropriate `SameSite` settings.
9. Add ownership checks to every todo mutation endpoint.

Example ASGI command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 🔐 Security Notes

- Passwords are stored as bcrypt hashes.
- JWTs expire after 120 minutes.
- JWT secrets and database credentials are loaded from environment variables.
- The browser cookie currently uses `document.cookie` with `path=/` and no `Secure`, `HttpOnly`, or `SameSite` options.
- Browser pages validate the cookie JWT.
- Todo update verifies that the todo belongs to the current user.
- Todo create associates the new todo with the current user.
- Todo delete currently does not validate current-user ownership.
- `GET /auth/` exposes all users, and `GET /todos/` exposes all todos.
- Use HTTPS and hardened cookie settings in production.
- Restrict unrestricted read endpoints and delete ownership checks before exposing the app publicly.

---

## 🗺️ Roadmap

- Add authentication tests and registration tests
- Add unique username enforcement
- Protect all todo read and delete endpoints with ownership checks
- Add role-based authorization
- Add refresh tokens or a safer session strategy
- Harden JWT cookies for production
- Add screenshots and a demo deployment
- Add CI/CD and automated deployment checks
- Add database migration tests
- Add an API schema and response models
- Add a license file

---

## 📜 License

No license file is currently included. The project is available for portfolio and educational use. Add a license file before distributing it under specific terms.

---

## 👨‍💻 Author

**Sanjay Karmakar**

Full-Stack Python Developer

- GitHub: [@sanjay-karmakar](https://github.com/sanjay-karmakar)
- LinkedIn: [Connect with me on LinkedIn](https://www.linkedin.com/in/sanjay-karmakar-a05827163)

### 📌 Tagline

*Turning ideas into clean, interactive full-stack web applications.*
