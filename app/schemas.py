from pydantic import BaseModel, Field


# Pydantic Schema for Request Validation
class UserRequest(BaseModel):
	first_name: str = Field(min_length=1, max_length=255)
	last_name: str = Field(min_length=1, max_length=255)
	email: str = Field(min_length=1, max_length=255)
	username: str = Field(min_length=1, max_length=255)
	password: str = Field(min_length=1, max_length=255)
	phone_number: str | None = Field(default=None, max_length=255)
	is_active: bool = Field(default=True)
	role: str | None = Field(default=None)


# Pydantic Schema for Request Validation
class TodoRequest(BaseModel):
	title: str = Field(min_length=1, max_length=200)
	description: str | None = Field(default=None, max_length=255)
	priority: int | None = Field(default=1, gt=0, lt=6)
	complete: bool | None = Field(default=False)
