from app.database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey


class Users(Base):
	__tablename__ = 'users'

	id = Column(Integer, primary_key=True, index=True)
	first_name = Column(String(255), nullable=False)
	last_name = Column(String(255), nullable=False)
	email = Column(String(255), unique=True, nullable=False)
	username = Column(String(255), nullable=False)
	password = Column(String(255), nullable=False)
	phone_number = Column(String(255), nullable=True)
	is_active = Column(Boolean, default=True)
	role = Column(String(255), nullable=True)


class Todos(Base):
	__tablename__ = 'todos'

	id = Column(Integer, primary_key=True, index=True)
	title = Column(String(255), unique=True, nullable=False)
	description = Column(String(255), nullable=True)
	priority = Column(Integer, nullable=True)
	complete = Column(Boolean, nullable=False)

	user_id = Column(Integer, ForeignKey('users.id'), nullable=False)