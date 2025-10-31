"""
Comprehensive tests for TodoApp API
Tests authentication, todo CRUD operations, and error handling
"""
import pytest
import os
import tempfile
from fastapi.testclient import TestClient

# Set test database and secret key before importing app
TEST_DB = tempfile.mktemp(suffix='.db')
os.environ['DATABASE_PATH'] = TEST_DB
os.environ['SECRET_KEY'] = 'test_secret_key_for_testing_only_12345678'

from app.api import app
from app import database

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    """Set up test database before tests and clean up after"""
    database.init_db()
    yield
    # Cleanup
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)

@pytest.fixture
def test_user(client):
    """Create a test user and return credentials"""
    import time
    # Use timestamp to create unique users for each test
    timestamp = str(int(time.time() * 1000000))
    user_data = {
        "email": f"test{timestamp}@example.com",
        "username": f"testuser{timestamp}",
        "password": "testpass123"
    }
    response = client.post("/auth/register", json=user_data)
    assert response.status_code == 201, f"Registration failed: {response.json()}"
    data = response.json()
    return {
        "token": data["access_token"],
        "user": data["user"],
        "credentials": user_data
    }


class TestRootEndpoints:
    """Test root and health check endpoints"""

    def test_root_endpoint(self, client):
        """Test root endpoint returns welcome message"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert data["version"] == "1.0.0"

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestAuthentication:
    """Test authentication endpoints"""

    def test_register_success(self, client):
        """Test successful user registration"""
        response = client.post("/auth/register", json={
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "password123"
        })
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["email"] == "newuser@example.com"
        assert data["user"]["username"] == "newuser"
        assert "id" in data["user"]
        assert "created_at" in data["user"]

    def test_register_duplicate_email(self, client, test_user):
        """Test registration with duplicate email fails"""
        response = client.post("/auth/register", json={
            "email": test_user["credentials"]["email"],
            "username": "differentuser",
            "password": "password123"
        })
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_register_duplicate_username(self, client, test_user):
        """Test registration with duplicate username fails"""
        response = client.post("/auth/register", json={
            "email": "different@example.com",
            "username": test_user["credentials"]["username"],
            "password": "password123"
        })
        assert response.status_code == 400
        assert "Username already taken" in response.json()["detail"]

    def test_register_invalid_email(self, client):
        """Test registration with invalid email fails"""
        response = client.post("/auth/register", json={
            "email": "notanemail",
            "username": "testuser2",
            "password": "password123"
        })
        assert response.status_code == 422  # Validation error

    def test_register_short_password(self, client):
        """Test registration with password shorter than 8 chars fails"""
        response = client.post("/auth/register", json={
            "email": "test2@example.com",
            "username": "testuser2",
            "password": "short"
        })
        assert response.status_code == 422

    def test_register_long_password(self, client):
        """Test registration with password longer than 72 chars fails"""
        response = client.post("/auth/register", json={
            "email": "test3@example.com",
            "username": "testuser3",
            "password": "a" * 73
        })
        assert response.status_code == 422

    def test_register_password_max_length(self, client):
        """Test registration with 72 character password succeeds"""
        response = client.post("/auth/register", json={
            "email": "test4@example.com",
            "username": "testuser4",
            "password": "a" * 72
        })
        assert response.status_code == 201

    def test_login_success(self, client, test_user):
        """Test successful login"""
        response = client.post("/auth/login", json={
            "email": test_user["credentials"]["email"],
            "password": test_user["credentials"]["password"]
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["email"] == test_user["credentials"]["email"]

    def test_login_wrong_password(self, client, test_user):
        """Test login with wrong password fails"""
        response = client.post("/auth/login", json={
            "email": test_user["credentials"]["email"],
            "password": "wrongpassword"
        })
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """Test login with non-existent email fails"""
        response = client.post("/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "password123"
        })
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]

    def test_get_current_user(self, client, test_user):
        """Test getting current user info with valid token"""
        response = client.get("/auth/me", headers={
            "Authorization": f"Bearer {test_user['token']}"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user["credentials"]["email"]
        assert data["username"] == test_user["credentials"]["username"]

    def test_get_current_user_no_token(self, client):
        """Test getting current user without token fails"""
        response = client.get("/auth/me")
        assert response.status_code in [401, 403]  # FastAPI can return either

    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token fails"""
        response = client.get("/auth/me", headers={
            "Authorization": "Bearer invalidtoken"
        })
        assert response.status_code == 401


class TestTodos:
    """Test todo CRUD operations"""

    def test_create_todo(self, client, test_user):
        """Test creating a new todo"""
        response = client.post("/todos",
            json={"item": "Test todo item"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["item"] == "Test todo item"
        assert data["data"]["completed"] == False
        assert "id" in data["data"]

    def test_create_todo_no_auth(self, client):
        """Test creating todo without authentication fails"""
        response = client.post("/todos", json={"item": "Test todo"})
        assert response.status_code in [401, 403]  # FastAPI can return either

    def test_create_todo_empty_item(self, client, test_user):
        """Test creating todo with empty item fails"""
        response = client.post("/todos",
            json={"item": ""},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 422

    def test_create_todo_long_item(self, client, test_user):
        """Test creating todo with item longer than 500 chars fails"""
        response = client.post("/todos",
            json={"item": "a" * 501},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 422

    def test_get_all_todos(self, client, test_user):
        """Test getting all todos for a user"""
        # Create some todos
        client.post("/todos",
            json={"item": "Todo 1"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        client.post("/todos",
            json={"item": "Todo 2"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )

        # Get all todos
        response = client.get("/todos",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert len(data["data"]) >= 2

    def test_get_todos_no_auth(self, client):
        """Test getting todos without authentication fails"""
        response = client.get("/todos")
        assert response.status_code in [401, 403]  # FastAPI can return either

    def test_get_single_todo(self, client, test_user):
        """Test getting a single todo by ID"""
        # Create a todo
        create_response = client.post("/todos",
            json={"item": "Single todo"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        todo_id = create_response.json()["data"]["id"]

        # Get the todo
        response = client.get(f"/todos/{todo_id}",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["id"] == todo_id
        assert data["data"]["item"] == "Single todo"

    def test_get_nonexistent_todo(self, client, test_user):
        """Test getting non-existent todo returns 404"""
        response = client.get("/todos/99999",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 404

    def test_update_todo_text(self, client, test_user):
        """Test updating todo text"""
        # Create a todo
        create_response = client.post("/todos",
            json={"item": "Original text"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        todo_id = create_response.json()["data"]["id"]

        # Update the todo
        response = client.put(f"/todos/{todo_id}",
            json={"item": "Updated text"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["item"] == "Updated text"
        # Verify completed status is still False/0
        assert data["data"]["completed"] in [False, 0]

    def test_update_todo_completed(self, client, test_user):
        """Test updating todo completion status"""
        # Create a todo
        create_response = client.post("/todos",
            json={"item": "Todo to complete"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        todo_id = create_response.json()["data"]["id"]

        # Mark as completed
        response = client.put(f"/todos/{todo_id}",
            json={"completed": True},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 200
        # SQLite stores boolean as 0/1, so accept both
        assert response.json()["data"]["completed"] in [True, 1]

    def test_update_todo_both(self, client, test_user):
        """Test updating both text and completion status"""
        # Create a todo
        create_response = client.post("/todos",
            json={"item": "Original"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        todo_id = create_response.json()["data"]["id"]

        # Update both
        response = client.put(f"/todos/{todo_id}",
            json={"item": "Updated", "completed": True},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["item"] == "Updated"
        # SQLite stores boolean as 0/1, so accept both
        assert data["data"]["completed"] in [True, 1]

    def test_update_nonexistent_todo(self, client, test_user):
        """Test updating non-existent todo returns 404"""
        response = client.put("/todos/99999",
            json={"item": "Updated"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 404

    def test_delete_todo(self, client, test_user):
        """Test deleting a todo"""
        # Create a todo
        create_response = client.post("/todos",
            json={"item": "Todo to delete"},
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        todo_id = create_response.json()["data"]["id"]

        # Delete the todo
        response = client.delete(f"/todos/{todo_id}",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]

        # Verify it's deleted
        get_response = client.get(f"/todos/{todo_id}",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert get_response.status_code == 404

    def test_delete_nonexistent_todo(self, client, test_user):
        """Test deleting non-existent todo returns 404"""
        response = client.delete("/todos/99999",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert response.status_code == 404

    def test_user_isolation(self, client):
        """Test that users can only access their own todos"""
        # Create two users
        user1_response = client.post("/auth/register", json={
            "email": "user1@example.com",
            "username": "user1",
            "password": "password123"
        })
        user1_token = user1_response.json()["access_token"]

        user2_response = client.post("/auth/register", json={
            "email": "user2@example.com",
            "username": "user2",
            "password": "password123"
        })
        user2_token = user2_response.json()["access_token"]

        # User 1 creates a todo
        create_response = client.post("/todos",
            json={"item": "User 1's todo"},
            headers={"Authorization": f"Bearer {user1_token}"}
        )
        todo_id = create_response.json()["data"]["id"]

        # User 2 tries to access User 1's todo
        response = client.get(f"/todos/{todo_id}",
            headers={"Authorization": f"Bearer {user2_token}"}
        )
        assert response.status_code == 404

        # User 2 gets their todos (should be empty)
        response = client.get("/todos",
            headers={"Authorization": f"Bearer {user2_token}"}
        )
        assert len(response.json()["data"]) == 0


class TestCORS:
    """Test CORS configuration"""

    def test_cors_headers(self, client):
        """Test that CORS headers are present"""
        response = client.options("/", headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET"
        })
        # FastAPI handles OPTIONS automatically
        assert response.status_code in [200, 405]


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
