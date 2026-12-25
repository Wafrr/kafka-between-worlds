import os
os.environ["DATABASE_URL"] = "sqlite:///test.db"
import uuid
import pytest
from fastapi.testclient import TestClient
from main import app

def signup():
    c = TestClient(app)
    body = {"username": "u" + uuid.uuid4().hex[:8], "password": "password123"}
    r = c.post("/api/auth/register", json=body)
    assert r.status_code == 201
    c.headers["Authorization"] = "Bearer " + r.json()["access_token"]
    return c, body

def test_duplicate_and_wrong_password():
    c, body = signup()
    assert c.post("/api/auth/register", json=body).status_code == 409
    assert c.post("/api/auth/login", json={**body, "password": "wrongpass1"}).status_code == 401

@pytest.mark.parametrize("name,pw", [("ab", "password123"), ("abc", "short"), ("' OR 1=1", "password123")])
def test_validation(name, pw):
    assert TestClient(app).post("/api/auth/register", json={"username": name, "password": pw}).status_code == 422

def test_protected_and_tampered_token():
    c, _ = signup()
    assert TestClient(app).get("/api/progress").status_code == 401
    c.headers["Authorization"] += "x"
    assert c.get("/api/progress").status_code == 401

def test_logout_revokes_both_tokens():
    c, _ = signup()
    old = c.cookies["refresh"]
    assert c.post("/api/auth/logout").status_code == 200
    c.cookies.set("refresh", old)
    assert c.post("/api/auth/refresh").status_code == 401
    assert c.get("/api/progress").status_code == 401

def test_progress_and_cheating():
    c, _ = signup()
    put = lambda **kw: c.put("/api/progress", json={"level": 1, "health": 3, "seconds": 60, **kw})
    assert put(level=4).status_code == 400
    assert put(health=99).status_code == 422
    assert put().json() == {"level": 1, "score": 1840}
