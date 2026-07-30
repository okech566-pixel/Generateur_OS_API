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


def test_list_os_empty(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.get("/api/ordres-service", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["items"] == []
    assert data["data"]["total"] == 0


def test_create_os(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.post(
        "/api/ordres-service",
        json={"type_os": "Commencement", "num_os": "OS001", "num_marche": "M2025-001"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["num_os"] == "OS001"
    assert data["data"]["type_os"] == "Commencement"


def test_create_os_invalid_type(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.post(
        "/api/ordres-service",
        json={"type_os": "Invalide", "num_os": "OS002"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_create_os_empty_num(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.post(
        "/api/ordres-service",
        json={"type_os": "Commencement", "num_os": ""},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_create_os_duplicate(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post(
        "/api/ordres-service",
        json={"type_os": "Reprise", "num_os": "OS003", "num_marche": "M2025-001"},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp = client.post(
        "/api/ordres-service",
        json={"type_os": "Reprise", "num_os": "OS003", "num_marche": "M2025-001"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 409


def test_get_os(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    create_resp = client.post(
        "/api/ordres-service",
        json={"type_os": "Commencement", "num_os": "OS004", "num_marche": "M2025-002"},
        headers={"Authorization": f"Bearer {token}"},
    )
    os_id = create_resp.json()["data"]["id"]
    resp = client.get(f"/api/ordres-service/{os_id}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["num_os"] == "OS004"


def test_get_os_not_found(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    resp = client.get(f"/api/ordres-service/{uuid.uuid4()}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 404


def test_update_os(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    create_resp = client.post(
        "/api/ordres-service",
        json={"type_os": "Commencement", "num_os": "OS005", "num_marche": "M2025-003"},
        headers={"Authorization": f"Bearer {token}"},
    )
    os_id = create_resp.json()["data"]["id"]
    resp = client.put(
        f"/api/ordres-service/{os_id}",
        json={"motif": "Travaux supplémentaires"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["motif"] == "Travaux supplémentaires"


def test_delete_os(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    create_resp = client.post(
        "/api/ordres-service",
        json={"type_os": "Arrêt", "num_os": "OS006", "num_marche": "M2025-004"},
        headers={"Authorization": f"Bearer {token}"},
    )
    os_id = create_resp.json()["data"]["id"]
    resp = client.delete(f"/api/ordres-service/{os_id}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    get_resp = client.get(f"/api/ordres-service/{os_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_resp.status_code == 404


def test_filter_os_by_type(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post("/api/ordres-service", json={"type_os": "Commencement", "num_os": "OS-C01", "num_marche": "M2025-C"}, headers={"Authorization": f"Bearer {token}"})
    client.post("/api/ordres-service", json={"type_os": "Reprise", "num_os": "OS-R01", "num_marche": "M2025-R"}, headers={"Authorization": f"Bearer {token}"})
    resp = client.get("/api/ordres-service?type_os=Reprise", headers={"Authorization": f"Bearer {token}"})
    data = resp.json()["data"]
    assert data["total"] == 1
    assert data["items"][0]["type_os"] == "Reprise"


def test_search_os(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post("/api/ordres-service", json={"type_os": "Commencement", "num_os": "OS-SEARCH", "num_marche": "M2025-S"}, headers={"Authorization": f"Bearer {token}"})
    resp = client.get("/api/ordres-service?q=SEARCH", headers={"Authorization": f"Bearer {token}"})
    assert resp.json()["data"]["total"] >= 1


def test_stats_endpoint(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post("/api/ordres-service", json={"type_os": "Commencement", "num_os": "OS-STAT1", "num_marche": "M2025-STAT"}, headers={"Authorization": f"Bearer {token}"})
    client.post("/api/ordres-service", json={"type_os": "Commencement", "num_os": "OS-STAT2", "num_marche": "M2025-STAT"}, headers={"Authorization": f"Bearer {token}"})
    client.post("/api/ordres-service", json={"type_os": "Arrêt", "num_os": "OS-STAT3", "num_marche": "M2025-STAT"}, headers={"Authorization": f"Bearer {token}"})
    resp = client.get("/api/ordres-service/stats", headers={"Authorization": f"Bearer {token}"})
    data = resp.json()["data"]
    assert data["total"] == 3
    assert data["commencement"] == 2
    assert data["arret"] == 1
    assert data["reprise"] == 0


def test_recent_endpoint(client, db_session):
    _create_admin(db_session)
    token = _get_token(client)
    client.post("/api/ordres-service", json={"type_os": "Commencement", "num_os": "OS-RECENT", "num_marche": "M2025-REC"}, headers={"Authorization": f"Bearer {token}"})
    resp = client.get("/api/ordres-service/recent?limit=5", headers={"Authorization": f"Bearer {token}"})
    data = resp.json()
    assert data["success"] is True
    assert len(data["data"]) == 1
