import os

from datetime import timedelta, datetime, timezone
from pprint import pprint
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError

import models
from database import get_db

from schemas import UserRequest
from sqlalchemy.orm import Session
from psycopg import IntegrityError

from starlette import status

router = APIRouter(
	prefix="/auth",
	tags=["auth"],
)

# For password hashing
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# For token decode
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Reusable Database Dependency
db_dependency = Annotated[Session, Depends(get_db)]

# For JWT Token
SECRET_KEY = os.environ.get("SECRET_KEY")
ALGORITHM = os.environ.get("ALGORITHM")


# READ ALL (GET) - Get all Todos
@router.get("/", status_code=status.HTTP_200_OK)
def read_all(db: db_dependency):
	return db.query(models.Users).all()


# CREATE (POST) - Endpoint to add a new user to the database
@router.post("/create-user", status_code=status.HTTP_201_CREATED)
def create_user(db: db_dependency, user_request: UserRequest):
	# Map validated Pydantic fields to the SQLAlchemy Users model
	#    and hash the plain-text password before saving
	user_model = models.Users(
		first_name=user_request.first_name,
		last_name=user_request.last_name,
		email=user_request.email,
		username=user_request.username,
		password=bcrypt_context.hash(user_request.password),
		phone_number=user_request.phone_number,
		role=user_request.role,
		is_active=True,
	)

	try:
		db.add(user_model)
		db.commit()
		db.refresh(user_model)
	except IntegrityError:
		db.rollback()
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists")



# Helper 1: Verify username and password against MySQL
def authenticate_user(username: str, password: str, db: db_dependency):
	user_model = db.query(models.Users).filter(models.Users.username == username).first()

	if not user_model:
		raise None

	if not bcrypt_context.verify(password, user_model.password):
		return None

	return user_model


# Helper 2: Create a signed JWT containing user details and expiration time
def create_access_token(username: str, user_id: int, user_role: str | None, expires_delta: timedelta):
	payload = {
		'sub': username,
		'id': user_id,
		'role': user_role,
		'exp': datetime.now(timezone.utc) + expires_delta,
	}
	return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# CREATE (POST) - Endpoint to login authenticate user
@router.post("/login", status_code=status.HTTP_200_OK)
def login_for_access_token(db: db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
	user = authenticate_user(form_data.username, form_data.password, db)
	# pprint(vars(user))

	if not user:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect username or password")
	else:
		token = create_access_token(user.username, user.id, user.role, timedelta(minutes=30))

		return {'access_token': token, 'token_type': 'bearer'}



# Helper 3: Get current user
def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
	try:
		payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

		username: str = payload.get("sub")
		user_id: str = payload.get("id")
		user_role: str = payload.get("role")

		if not username or not user_id:
			raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

		return {'username': username, 'user_id': user_id, 'user_role': user_role}
	except JWTError:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
