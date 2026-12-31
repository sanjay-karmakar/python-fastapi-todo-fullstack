import os
from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app.database import Base
from main import app
from app.routers.auth import bcrypt_context

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import pytest
from app import models

load_dotenv()

# 1. Connect to your brand-new PostgreSQL test database
DB_TYPE = os.environ.get("DB_TYPE", "postgres").lower()
DB_USER = os.environ.get("DB_USER")
DB_PASS = os.environ.get("DB_PASS")
DB_HOST = os.environ.get("DB_HOST")
DB_NAME = os.environ.get("DB_NAME")

auth = f"{DB_USER}:{DB_PASS}" if DB_PASS else DB_USER

if DB_TYPE == "postgres":
	DB_PORT = os.environ.get("DB_PORT", 5432)
	DATABASE_URL = f"postgresql+psycopg://{auth}@{DB_HOST}:{DB_PORT}/fastapi_todo_fullstack_test"
else:
	DB_PORT = os.environ.get("DB_PORT", 3306)
	DATABASE_URL = f"mysql+pymysql://{auth}@{DB_HOST}:{DB_PORT}/fastapi_todo_fullstack_test"

engine = create_engine(
	DATABASE_URL,
	pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Automatically create the 'users' and 'todos' tables inside python_todoapp_test
Base.metadata.create_all(engine)


# 2. Fake database connection (points tests to python_todoapp_test instead of python_todoapp)
def override_get_db():
	db = TestingSessionLocal()
	try:
		yield db
	finally:
		db.close()


# 3. Fake logged-in user
def override_get_current_user():
	return {'username': 'superadmin', 'user_id': 1, 'user_role': 'admin'}


client = TestClient(app)


@pytest.fixture
def test_todo():  # Execution Order: 2
	db = TestingSessionLocal()  # Execution Order: 3

	# Create user #1 first (required by PostgreSQL foreign key + non-nullable phone_number)
	user = models.Users(
		id=1,
		first_name='Test',
		last_name='User',
		email='testuser@mailinator.com',
		username='testuser',
		password=bcrypt_context.hash('12345678'),
		is_active=True,
		role='admin',
	)
	db.add(user)
	db.commit()  # Execution Order: 4
	db.refresh(user)  # Execution Order: 5

	# Create a sample todo linked to user #1
	todo = models.Todos(
		title="Learn to code!",
		description="Need to learn to code!",
		priority=2,
		complete=False,
		user_id=1,
	)
	db.add(todo)  # Execution Order: 6
	db.commit()  # Execution Order: 7
	db.close()  # Execution Order: 8

	yield todo  # Execution Order: 9, Hits yield todo, pauses test_todo(), and hands todo over to test_read_all

	# Execution Order: 13, Once test_read_all finishes (even if an assert failed),
	# pytest jumps back into test_todo() right after yield todo

	# Clean up both tables and reset ID counters after the test finishes
	with engine.connect() as connection:  # Execution Order: 14
		connection.execute(text("DELETE from todos"))  # Execution Order: 15
		connection.execute(text("DELETE from users"))  # Execution Order: 16
		connection.execute(text("ALTER SEQUENCE todos_id_seq RESTART WITH 1;"))  # Execution Order: 17
		connection.execute(text("ALTER SEQUENCE users_id_seq RESTART WITH 1;"))  # Execution Order: 18
		connection.commit()  # Execution Order: 19


@pytest.fixture
def test_user():
	user = models.Users(
		id=1,
		first_name='Super',
		last_name='Admin',
		email='superadmin@mailinator.com',
		username='superadmin',
		password='12345678',
		is_active=True,
		role='admin',
	)
	db = TestingSessionLocal()

	db.add(user)
	db.commit()
	db.refresh(user)
	db.close()

	yield user

	with engine.connect() as connection:
		connection.execute(text("DELETE from users"))
		connection.commit()