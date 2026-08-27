def test_create_and_redirect(client, auth_headers):
    response = client.post(
        "/links",
        json={"target_url": "https://example.com/some/long/path"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["click_count"] == 0
    code = body["code"]

    redirect = client.get(f"/{code}", follow_redirects=False)
    assert redirect.status_code == 302
    assert redirect.headers["location"] == "https://example.com/some/long/path"


def test_create_with_custom_alias(client, auth_headers):
    response = client.post(
        "/links",
        json={"target_url": "https://example.com", "custom_alias": "my-alias"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["code"] == "my-alias"

    duplicate = client.post(
        "/links",
        json={"target_url": "https://example.org", "custom_alias": "my-alias"},
        headers=auth_headers,
    )
    assert duplicate.status_code == 409


def test_stats_track_click_count(client, auth_headers):
    create = client.post("/links", json={"target_url": "https://example.com"}, headers=auth_headers)
    code = create.json()["code"]

    client.get(f"/{code}", follow_redirects=False)
    client.get(f"/{code}", follow_redirects=False)

    stats = client.get(f"/links/{code}/stats", headers=auth_headers)
    assert stats.status_code == 200
    assert stats.json()["click_count"] == 2


def test_redirect_unknown_code_404(client):
    response = client.get("/does-not-exist", follow_redirects=False)
    assert response.status_code == 404


def test_health_check_not_shadowed_by_redirect_route(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_delete_link(client, auth_headers):
    create = client.post("/links", json={"target_url": "https://example.com"}, headers=auth_headers)
    code = create.json()["code"]

    delete = client.delete(f"/links/{code}", headers=auth_headers)
    assert delete.status_code == 204

    stats = client.get(f"/links/{code}/stats", headers=auth_headers)
    assert stats.status_code == 404


def test_cannot_access_other_users_link(client, auth_headers):
    create = client.post("/links", json={"target_url": "https://example.com"}, headers=auth_headers)
    code = create.json()["code"]

    client.post("/auth/register", json={"username": "mallory", "password": "supersecret1"})
    other_login = client.post("/auth/login", data={"username": "mallory", "password": "supersecret1"})
    other_headers = {"Authorization": f"Bearer {other_login.json()['access_token']}"}

    response = client.get(f"/links/{code}/stats", headers=other_headers)
    assert response.status_code == 404
