from pprint import pprint
from typing import Annotated

from app.database import get_db

from fastapi import APIRouter, Depends, HTTPException, Path, Request
from app.schemas import TodoRequest
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from app import models

from starlette import status

# For templating
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse


# The dot (.) in from .auth import get_current_user signals a relative import—it tells Python to look for auth.py
# inside the exact same package folder (routers/) as the current file (todos.py).
from .auth import get_current_user


router = APIRouter(
	prefix="/todos",
	tags=["todos"],
)

# Reusable Dependency Annotation
db_dependency = Annotated[Session, Depends(get_db)]

# creates a reusable type alias that instructs FastAPI to run get_current_user before a route executes and
# pass the returned user dictionary into your endpoint.

# Annotated[...] (from Python's built-in typing module):

# Depends(get_current_user): Tells FastAPI to execute your get_current_user function automatically
# whenever a route using this dependency is called.
user_dependency = Annotated[dict, Depends(get_current_user)]


# For templating
templates = Jinja2Templates(directory="app/templates")



### If not logged in redirect ###
def redirect_to_login():
	redirect_response = RedirectResponse(url="/auth/login", status_code=status.HTTP_302_FOUND)
	redirect_response.delete_cookie(key="access_token")
	return redirect_response
### If not logged in redirect ###


### Pages ###
@router.get("/all-todos", name="all-todos")
def render_all_todos(request: Request, db: db_dependency):
	token = request.cookies.get("access_token")
	if not token:
		return redirect_to_login()

	try:
		user = get_current_user(token)

		if user is None:
			return redirect_to_login()

		todos = db.query(models.Todos).filter(models.Todos.user_id == user.get("user_id")).all()
		return templates.TemplateResponse(
			request=request,
			name="todos/todos.html",
			context={
				"todos": todos,
				"user": user,
			}
		)
	except (HTTPException, SQLAlchemyError):
		return redirect_to_login()


@router.get("/add-todo", name="add-todo")
def render_add_todo(request: Request):
	token = request.cookies.get("access_token")
	if token is None:
		return redirect_to_login()

	# Validate JWT token only (redirect to log in if invalid/expired)
	try:
		user = get_current_user(token)
		if user is None:
			return redirect_to_login()

		return templates.TemplateResponse(
			request=request,
			name="todos/add_todo.html",
			context={
				"user": user,
			}
		)

	except (HTTPException, SQLAlchemyError):
		return redirect_to_login()


@router.get("/edit-todo/{todo_id}", name="edit-todo")
def render_edit_todo(request: Request, db: db_dependency, todo_id: int = Path(gt=0)):
	token = request.cookies.get("access_token")
	if token is None:
		return redirect_to_login()

	# 1. Validate JWT token only (redirect to log in if invalid/expired)
	try:
		user = get_current_user(token)
		if user is None:
			return redirect_to_login()
	except HTTPException:
		return redirect_to_login()

	# 2. Fetch todo owned by the current user (redirect to todo list if not found)
	try:
		todo_model = db.query(models.Todos).filter(models.Todos.id == todo_id, models.Todos.user_id == user.get("user_id")).first()
		if todo_model is None:
			return RedirectResponse(url="/todos/all-todos", status_code=status.HTTP_302_FOUND)

		return templates.TemplateResponse(
			request=request,
			name="todos/edit_todo.html",
			context={
				"todo": todo_model,
				"user": user
			}
		)
	except SQLAlchemyError:
		return RedirectResponse(url="/todos/all-todos", status_code=status.HTTP_302_FOUND)

### Endpoints ###



# READ ALL (GET) - Get all Todos
@router.get("/", status_code=status.HTTP_200_OK)
async def read_all(db: db_dependency):
	return db.query(models.Todos).all()


# CREATE (POST) - Endpoint to add a new todo item to the database
@router.post("/create-todo", status_code=status.HTTP_201_CREATED)
def create_todo(db: db_dependency, user: user_dependency, todo_request: TodoRequest):
	# Convert validated Pydantic data into a SQLAlchemy ORM model instance.
	# At this point, todo_model.id is None because MySQL hasn't saved it yet.
	todo_model = models.Todos(**todo_request.model_dump(), user_id=user.get("user_id"))

	try:
		# Stage the new record in the current database session (pending transaction)
		db.add(todo_model)

		# Execute the INSERT statement and permanently save the record to MySQL
		db.commit()

		# Reload the object from MySQL to fetch database-generated values (like the auto-incremented id)
		db.refresh(todo_model)

		# Return the newly created record (FastAPI automatically serializes it to JSON)
		return todo_model

	except IntegrityError:
		db.rollback()
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
		                    detail='Invalid user_id or database constraint violated.')

	except SQLAlchemyError:
		db.rollback()
		raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
		                    detail='Database error occurred while creating the todo.')


# READ ONE BY ID (GET) - Get Todo by ID
@router.get("/{todo_id}", status_code=status.HTTP_200_OK)
async def read_one(db: db_dependency, todo_id: int = Path(gt=0)):
	todo_model = db.query(models.Todos).filter(models.Todos.id == todo_id).first()

	if todo_model is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Not found.')

	return todo_model


# UPDATE (PUT) - Endpoint to update a todo item to the database
@router.put("/update-todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def update_todo(db: db_dependency, user: user_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)):
	# Fetch the existing record from MySQL
	todo_model = db.query(models.Todos).filter(models.Todos.id == todo_id).filter(models.Todos.user_id == user.get("user_id")).first()

	# Return 404 if the ID doesn't exist
	if todo_model is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Not found.')

	# Overwrite the existing fields with the validated request data
	todo_model.title = todo_request.title
	todo_model.description = todo_request.description
	todo_model.priority = todo_request.priority
	todo_model.complete = todo_request.complete

	# Stage and save the updated record to MySQL
	try:
		db.add(todo_model)
		db.commit()
	except IntegrityError:
		db.rollback()
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='A todo with this title already exists.')



# DELETE (DELETE) - Delete an existing todo by ID
@router.delete("/delete-todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(db: db_dependency, todo_id: int = Path(gt=0)):
	todo_model = db.query(models.Todos).filter(models.Todos.id == todo_id).first()

	# Return 404 if the ID doesn't exist
	if todo_model is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Not found.')

	# Stage the record for deletion and commit the change to MySQL
	db.delete(todo_model)
	db.commit()