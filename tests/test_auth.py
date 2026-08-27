def test_register_and_login(client):
    response = client.post("/auth/register", json={"username": "bob", "password": "supersecret1"})
    assert response.status_code == 201
    assert response.json()["username"] == "bob"

    response = client.post("/auth/login", data={"username": "bob", "password": "supersecret1"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_register_duplicate_username(client):
    client.post("/auth/register", json={"username": "bob", "password": "supersecret1"})
    response = client.post("/auth/register", json={"username": "bob", "password": "anotherpass1"})
    assert response.status_code == 400


def test_login_wrong_password(client):
    client.post("/auth/register", json={"username": "bob", "password": "supersecret1"})
    response = client.post("/auth/login", data={"username": "bob", "password": "wrongpass"})
    assert response.status_code == 401


def test_protected_route_requires_token(client):
    response = client.get("/links")
    assert response.status_code == 401
