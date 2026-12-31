from starlette import status
from .utils import *
from app.routers.todos import get_db, get_current_user

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


# Read All
def test_read_all(test_todo):  # Execution Order: 1
	response = client.get("/todos")  # Execution Order: 10
	assert response.status_code == status.HTTP_200_OK  # Execution Order: 11
	assert response.json() == [
		{
			"id": 1,
			"title": "Learn to code!",
			"description": "Need to learn to code!",
			"priority": 2,
			"complete": False,
			"user_id": 1,
		}
	]  # Execution Order: 12


# CREATE (POST) - Endpoint to add a new todo item to the database
def test_create_todo(test_todo):
	request_data = {
		"title": "New todo!",
		"description": "New todo description!",
		"priority": 5,
		"complete": False,
		"user_id": 1
	}
	response = client.post("/todos/create-todo", json=request_data)
	assert response.status_code == status.HTTP_201_CREATED

	db = TestingSessionLocal()
	todo_model = db.query(models.Todos).filter(models.Todos.id == 2).first()
	db.close()

	assert todo_model.title == request_data.get("title")
	assert todo_model.description == request_data.get("description")
	assert todo_model.priority == request_data.get("priority")
	assert todo_model.complete == request_data.get("complete")
	assert todo_model.user_id == request_data.get("user_id")


# READ ONE BY ID (GET)
def test_read_one(test_todo):
	response = client.get("/todos/1")
	assert response.status_code == status.HTTP_200_OK
	assert response.json() == {
		"id": 1,
		"title": "Learn to code!",
		"description": "Need to learn to code!",
		"priority": 2,
		"complete": False,
		"user_id": 1,
	}


# READ ONE BY ID (GET) - NOT FOUND
def test_read_one_not_found(test_todo):
	response = client.get("/todos/999")
	assert response.status_code == status.HTTP_404_NOT_FOUND
	assert response.json() == {"detail": "Not found."}


# UPDATE (PUT) - Endpoint to update a todo item to the database
def test_update_todo(test_todo):
	request_data = {
		"title": "New updated todo!",
		"description": "Updated description!",
		"priority": 4,
		"complete": True,
	}

	response = client.put("/todos/update-todo/1", json=request_data)
	assert response.status_code == status.HTTP_204_NO_CONTENT

	db = TestingSessionLocal()
	todo_model = db.query(models.Todos).filter(models.Todos.id == 1).first()
	db.close()

	assert todo_model.title == request_data.get("title")
	assert todo_model.description == request_data.get("description")
	assert todo_model.priority == request_data.get("priority")
	assert todo_model.complete == request_data.get("complete")


# UPDATE (PUT) - NOT FOUND
def test_update_todo_not_found(test_todo):
	request_data = {
		"title": "New updated todo!",
		"description": "Updated description!",
		"priority": 4,
		"complete": True,
	}
	response = client.put("/todos/update-todo/999", json=request_data)
	assert response.status_code == status.HTTP_404_NOT_FOUND
	assert response.json() == {"detail": "Not found."}


# DELETE (DELETE) - Delete an existing todo by ID
def test_delete_todo(test_todo):
	response = client.delete("/todos/delete-todo/1")
	assert response.status_code == status.HTTP_204_NO_CONTENT

	db = TestingSessionLocal()
	todo_model = db.query(models.Todos).filter(models.Todos.id == 1).first()
	db.close()

	assert todo_model is None


# DELETE (DELETE) - NOT FOUND
def test_delete_todo_not_found(test_todo):
	response = client.delete("/todos/delete-todo/999")
	assert response.status_code == status.HTTP_404_NOT_FOUND
	assert response.json() == {"detail": "Not found."}
