def test_register_user_success(client):
    """Test successful user registration."""
    response = client.post("/auth/register", json={
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "password123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "testuser@example.com"
    assert "id" in data
    assert "password" not in data
    assert "password_hash" not in data


def test_register_duplicate_email(client):
    """Test rejection when registering with an existing email."""
    # First registration
    client.post("/auth/register", json={
        "username": "user1",
        "email": "duplicate@example.com",
        "password": "password123"
    })
    # Second registration with same email
    response = client.post("/auth/register", json={
        "username": "user2",
        "email": "duplicate@example.com",
        "password": "differentpassword"
    })
    assert response.status_code == 409
    assert "Email is already registered" in response.json()["detail"]


def test_login_success(client):
    """Test successful login returns access token and user info."""
    client.post("/auth/register", json={
        "username": "loginuser",
        "email": "login@example.com",
        "password": "correctpassword"
    })
    response = client.post("/auth/login", json={
        "email": "login@example.com",
        "password": "correctpassword"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "login@example.com"


def test_login_invalid_password(client):
    """Test login failure with wrong password."""
    client.post("/auth/register", json={
        "username": "wrongpwuser",
        "email": "wrongpw@example.com",
        "password": "correctpassword"
    })
    response = client.post("/auth/login", json={
        "email": "wrongpw@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]


def test_get_current_user_me(client):
    """Test fetching authenticated user profile."""
    # Register & login
    client.post("/auth/register", json={
        "username": "meuser",
        "email": "me@example.com",
        "password": "password123"
    })
    login_resp = client.post("/auth/login", json={
        "email": "me@example.com",
        "password": "password123"
    })
    token = login_resp.json()["access_token"]

    # Request /users/me
    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "meuser"
    assert data["email"] == "me@example.com"


def test_access_protected_endpoint_without_token(client):
    """Verify that unauthenticated requests to protected endpoints return 401."""
    response = client.get("/users/me")
    assert response.status_code == 401
