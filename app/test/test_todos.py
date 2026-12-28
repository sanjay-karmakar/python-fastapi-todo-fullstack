from starlette import status
from .utils import *
from routers.todos import get_db, get_current_user


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


# Read All
def test_read_all(test_todo):	# Execution Order: 1
	response = client.get("/todos")		# Execution Order: 10
	assert response.status_code == status.HTTP_200_OK	# Execution Order: 11
	assert response.json() == [
		{
			"id": 1,
			"title": "Learn to code!",
			"description": "Need to learn to code!",
			"priority": 2,
			"complete": False,
			"user_id": 1,
		}
	]	# Execution Order: 12
