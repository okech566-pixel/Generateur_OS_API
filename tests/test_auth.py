from app.core.security import hash_password, verify_password, create_access_token, decode_token, create_refresh_token
from app.models.user import User
from app.core.constants import Role


def test_password_hashing():
    h = hash_password("secret123")
    assert verify_password("secret123", h)
    assert not verify_password("wrong", h)


def test_jwt_token():
    token = create_access_token({"sub": "admin", "role": Role.ADMIN.value})
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "admin"
    assert payload["role"] == Role.ADMIN.value
    assert "jti" in payload
    assert "exp" in payload
    assert "iat" in payload


def test_refresh_token():
    token = create_refresh_token({"sub": "admin", "role": Role.AGENT.value, "type": "refresh"})
    payload = decode_token(token)
    assert payload is not None
    assert payload["type"] == "refresh"
    assert payload["sub"] == "admin"


def test_login(client, db_session):
    admin = User(
        username="admin",
        hashed_password=hash_password("admin123"),
        full_name="Admin",
        role=Role.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()

    resp = client.post("/api/auth/login", json={
        "username": "admin", "password": "admin123"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid(client):
    resp = client.post("/api/auth/login", json={
        "username": "nobody", "password": "x"
    })
    assert resp.status_code == 401


def test_refresh(client, db_session):
    admin = User(
        username="admin",
        hashed_password=hash_password("admin123"),
        full_name="Admin",
        role=Role.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()

    login_resp = client.post("/api/auth/login", json={
        "username": "admin", "password": "admin123"
    })
    refresh_token = login_resp.json()["refresh_token"]

    resp = client.post("/api/auth/refresh", json={
        "refresh_token": refresh_token
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_me(client, db_session):
    admin = User(
        username="admin",
        hashed_password=hash_password("admin123"),
        full_name="Admin User",
        role=Role.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()

    login_resp = client.post("/api/auth/login", json={
        "username": "admin", "password": "admin123"
    })
    token = login_resp.json()["access_token"]

    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["username"] == "admin"
    assert data["role"] == Role.ADMIN.value
    assert data["full_name"] == "Admin User"
    assert "id" in data


def test_logout(client, db_session):
    admin = User(
        username="admin",
        hashed_password=hash_password("admin123"),
        full_name="Admin",
        role=Role.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()

    login_resp = client.post("/api/auth/login", json={
        "username": "admin", "password": "admin123"
    })
    data = login_resp.json()
    access_token = data["access_token"]
    refresh_token = data["refresh_token"]

    resp = client.post(
        "/api/auth/logout",
        json={"refresh_token": refresh_token},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 200
