import os
import tempfile
import pytest

from app.app import create_app


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    app = create_app({"TESTING": True, "DATABASE": db_path})
    with app.test_client() as test_client:
        yield test_client
    os.close(db_fd)
    if os.path.exists(db_path):
        os.remove(db_path)


def test_add_and_view_student(client):
    res = client.post(
        "/students",
        data={
            "name": "Ahab Khan",
            "email": "ahab@example.com",
            "course": "Software Engineering",
            "semester": "7th",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Ahab Khan" in res.data
    assert b"Software Engineering" in res.data


def test_update_student(client):
    client.post(
        "/students",
        data={
            "name": "Ali Raza",
            "email": "ali@example.com",
            "course": "Data Science",
            "semester": "6th",
        },
    )
    res = client.post(
        "/students/1/update",
        data={
            "name": "Ali Raza Updated",
            "email": "ali.updated@example.com",
            "course": "Data Science",
            "semester": "7th",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Ali Raza Updated" in res.data


def test_delete_student(client):
    client.post(
        "/students",
        data={
            "name": "Test Student",
            "email": "test@example.com",
            "course": "DevOps",
            "semester": "7th",
        },
    )
    res = client.post("/students/1/delete", follow_redirects=True)
    assert res.status_code == 200
    assert b"Test Student" not in res.data


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"