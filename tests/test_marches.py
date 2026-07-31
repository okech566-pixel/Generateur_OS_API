import uuid

from app.core.constants import Role
from app.core.security import hash_password
from app.models.user import User


def _create_admin(db_session):
    admin = User(
        username="admin",
        hashed_password=hash_password("admin123"),
        full_name="Admin",
        role=Role.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()
    return admin


def _get_token(client):
    return client.post("/api/auth/login", json={
        "username": "admin", "password": "admin123"
    }).json()["access_token"]


def test_list_marches_empty(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.get("/api/marches", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["items"] == []
    assert data["data"]["total"] == 0
    assert data["data"]["page"] == 1


def test_create_marche(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.post(
        "/api/marches",
        json={"numero_marche": "M2025-001", "objet_marche": "Travaux route", "societe": "Batimat", "gerant": "M. Dupont", "directeur": "M. Martin", "date_creation": "01/01/2025"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["numero_marche"] == "M2025-001"
    assert data["data"]["societe"] == "Batimat"
    assert data["data"]["gerant"] == "M. Dupont"
    assert data["data"]["directeur"] == "M. Martin"
    assert data["data"]["date_creation"] == "01/01/2025"


def test_create_marche_duplicate(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post(
        "/api/marches",
        json={"numero_marche": "M2025-001"},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp = client.post(
        "/api/marches",
        json={"numero_marche": "M2025-001"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 409


def test_create_marche_empty_numero(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.post(
        "/api/marches",
        json={"numero_marche": ""},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_get_marche(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    create_resp = client.post(
        "/api/marches",
        json={"numero_marche": "M2025-002"},
        headers={"Authorization": f"Bearer {token}"},
    )
    marche_id = create_resp.json()["data"]["id"]
    resp = client.get(f"/api/marches/{marche_id}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["numero_marche"] == "M2025-002"


def test_get_marche_not_found(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.get(f"/api/marches/{uuid.uuid4()}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 404


def test_update_marche(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    create_resp = client.post(
        "/api/marches",
        json={"numero_marche": "M2025-003", "objet_marche": "Ancien objet"},
        headers={"Authorization": f"Bearer {token}"},
    )
    marche_id = create_resp.json()["data"]["id"]
    resp = client.put(
        f"/api/marches/{marche_id}",
        json={"objet_marche": "Nouvel objet"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["objet_marche"] == "Nouvel objet"


def test_update_marche_new_fields(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    create_resp = client.post(
        "/api/marches",
        json={"numero_marche": "M2025-030", "societe": "Batimat"},
        headers={"Authorization": f"Bearer {token}"},
    )
    marche_id = create_resp.json()["data"]["id"]
    resp = client.put(
        f"/api/marches/{marche_id}",
        json={"societe": "Sotraco", "gerant": "M. Ali", "directeur": "Mme Zohra", "date_creation": "15/02/2025"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["societe"] == "Sotraco"
    assert data["gerant"] == "M. Ali"
    assert data["directeur"] == "Mme Zohra"
    assert data["date_creation"] == "15/02/2025"


def test_update_marche_not_found(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.put(
        f"/api/marches/{uuid.uuid4()}",
        json={"objet_marche": "test"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_delete_marche(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    create_resp = client.post(
        "/api/marches",
        json={"numero_marche": "M2025-004"},
        headers={"Authorization": f"Bearer {token}"},
    )
    marche_id = create_resp.json()["data"]["id"]
    resp = client.delete(f"/api/marches/{marche_id}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    get_resp = client.get(f"/api/marches/{marche_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_resp.status_code == 404


def test_delete_marche_not_found(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.delete(f"/api/marches/{uuid.uuid4()}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 404


def test_search_marche(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post("/api/marches", json={"numero_marche": "M2025-AAA"}, headers={"Authorization": f"Bearer {token}"})
    resp = client.get("/api/marches?q=AAA", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["total"] == 1


def test_pagination_marche(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    for i in range(5):
        client.post("/api/marches", json={"numero_marche": f"M2025-P{i:03d}"}, headers={"Authorization": f"Bearer {token}"})
    resp = client.get("/api/marches?page=1&page_size=2", headers={"Authorization": f"Bearer {token}"})
    data = resp.json()["data"]
    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["pages"] == 3


def test_sort_marche(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post("/api/marches", json={"numero_marche": "M2025-Z"}, headers={"Authorization": f"Bearer {token}"})
    client.post("/api/marches", json={"numero_marche": "M2025-A"}, headers={"Authorization": f"Bearer {token}"})
    resp = client.get("/api/marches?sort_by=numero_marche&sort_order=asc", headers={"Authorization": f"Bearer {token}"})
    items = resp.json()["data"]["items"]
    assert items[0]["numero_marche"] == "M2025-A"
    assert items[-1]["numero_marche"] == "M2025-Z"


def test_marche_permission_denied(client, db_session):
    from app.core.constants import Role
    user = User(
        username="readonly",
        hashed_password=hash_password("read123"),
        full_name="Read Only",
        role=Role.READ_ONLY.value,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    token = client.post("/api/auth/login", json={"username": "readonly", "password": "read123"}).json()["access_token"]
    resp = client.post("/api/marches", json={"numero_marche": "M2025-X"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 403
