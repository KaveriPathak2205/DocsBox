"""DocsBox backend regression tests — auth, docs, favorites, recent, and Claude chat."""
import os
import uuid
import time
import pytest
import requests

BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL', 'https://ai-docs-browser.preview.emergentagent.com').rstrip('/')
API = f"{BASE_URL}/api"

RAND = uuid.uuid4().hex[:8]
NEW_EMAIL = f"test_{RAND}@docsbox.io"
NEW_PASSWORD = "testpass123"


@pytest.fixture(scope="module")
def session():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


@pytest.fixture(scope="module")
def token_and_user(session):
    r = session.post(f"{API}/auth/signup", json={
        "email": NEW_EMAIL, "password": NEW_PASSWORD, "name": "Reg Tester"
    }, timeout=15)
    assert r.status_code == 200, f"signup failed: {r.status_code} {r.text}"
    data = r.json()
    assert "token" in data and "user" in data
    assert data["user"]["email"] == NEW_EMAIL
    return data["token"], data["user"]


@pytest.fixture(scope="module")
def auth_headers(token_and_user):
    token, _ = token_and_user
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


# ---------- root/health ----------
def test_root(session):
    r = session.get(f"{API}/", timeout=10)
    assert r.status_code == 200
    body = r.json()
    assert body.get("docs") == 15


# ---------- auth ----------
class TestAuth:
    def test_signup_creates_user(self, token_and_user):
        token, user = token_and_user
        assert token
        assert user["id"]
        assert user["email"] == NEW_EMAIL

    def test_login_wrong_password_401(self, session):
        r = session.post(f"{API}/auth/login", json={"email": NEW_EMAIL, "password": "WRONGPW"}, timeout=10)
        assert r.status_code == 401

    def test_login_correct_password_200(self, session):
        r = session.post(f"{API}/auth/login", json={"email": NEW_EMAIL, "password": NEW_PASSWORD}, timeout=10)
        assert r.status_code == 200
        assert "token" in r.json()

    def test_me_requires_token(self, session):
        r = session.get(f"{API}/auth/me", timeout=10)
        assert r.status_code in (401, 403)

    def test_me_with_token(self, session, auth_headers):
        r = session.get(f"{API}/auth/me", headers=auth_headers, timeout=10)
        assert r.status_code == 200
        assert r.json()["email"] == NEW_EMAIL


# ---------- docs catalog ----------
class TestDocs:
    def test_list_docs_returns_15(self, session):
        r = session.get(f"{API}/docs", timeout=10)
        assert r.status_code == 200
        docs = r.json()
        assert len(docs) == 15
        first = docs[0]
        for k in ("slug", "name", "category", "tab_color", "logo_url"):
            assert k in first

    def test_get_doc_requires_auth(self, session):
        r = session.get(f"{API}/docs/react", timeout=10)
        assert r.status_code in (401, 403)

    def test_get_doc_react_with_sections(self, session, auth_headers):
        r = session.get(f"{API}/docs/react", headers=auth_headers, timeout=10)
        assert r.status_code == 200
        data = r.json()
        assert data["slug"] == "react"
        assert isinstance(data["sections"], list) and len(data["sections"]) > 0
        assert any(s["id"] == "useeffect" for s in data["sections"])

    def test_get_doc_404(self, session, auth_headers):
        r = session.get(f"{API}/docs/nonexistent", headers=auth_headers, timeout=10)
        assert r.status_code == 404


# ---------- recent ----------
class TestRecent:
    def test_recent_reflects_view(self, session, auth_headers):
        # view two docs
        session.get(f"{API}/docs/python", headers=auth_headers, timeout=10)
        time.sleep(0.5)
        session.get(f"{API}/docs/react", headers=auth_headers, timeout=10)
        r = session.get(f"{API}/recent", headers=auth_headers, timeout=10)
        assert r.status_code == 200
        recent = r.json()
        slugs = [d["slug"] for d in recent]
        assert "react" in slugs and "python" in slugs
        # react must be before python (more recent)
        assert slugs.index("react") < slugs.index("python")


# ---------- favorites ----------
class TestFavorites:
    def test_add_and_list_favorite(self, session, auth_headers):
        r = session.post(f"{API}/favorites", json={"slug": "react"}, headers=auth_headers, timeout=10)
        assert r.status_code == 200
        r2 = session.get(f"{API}/favorites", headers=auth_headers, timeout=10)
        assert r2.status_code == 200
        assert any(d["slug"] == "react" for d in r2.json())
        r3 = session.get(f"{API}/favorites/slugs", headers=auth_headers, timeout=10)
        assert r3.status_code == 200
        assert "react" in r3.json()

    def test_add_favorite_invalid_slug(self, session, auth_headers):
        r = session.post(f"{API}/favorites", json={"slug": "no-such-doc"}, headers=auth_headers, timeout=10)
        assert r.status_code == 404

    def test_remove_favorite(self, session, auth_headers):
        session.post(f"{API}/favorites", json={"slug": "react"}, headers=auth_headers, timeout=10)
        r = session.delete(f"{API}/favorites/react", headers=auth_headers, timeout=10)
        assert r.status_code == 200
        r2 = session.get(f"{API}/favorites/slugs", headers=auth_headers, timeout=10)
        assert "react" not in r2.json()


# ---------- chat (Claude via emergentintegrations) ----------
class TestChat:
    session_id = f"testsess_{uuid.uuid4().hex[:8]}"

    def test_chat_post_returns_assistant(self, session, auth_headers):
        r = session.post(
            f"{API}/docs/react/chat",
            json={"session_id": self.session_id, "message": "How does useEffect work and when does it run?"},
            headers=auth_headers,
            timeout=90,
        )
        assert r.status_code == 200, f"chat failed: {r.status_code} {r.text}"
        msg = r.json()
        assert msg["role"] == "assistant"
        assert isinstance(msg["content"], str) and len(msg["content"].strip()) > 0
        # source should point at useeffect section
        assert msg.get("source") is not None
        assert msg["source"]["section_id"] == "useeffect"

    def test_chat_history_has_both_turns(self, session, auth_headers):
        r = session.get(
            f"{API}/docs/react/chat",
            params={"session_id": self.session_id},
            headers=auth_headers,
            timeout=15,
        )
        assert r.status_code == 200
        msgs = r.json()["messages"]
        roles = [m["role"] for m in msgs]
        assert "user" in roles and "assistant" in roles
        assert len(msgs) >= 2

    def test_chat_empty_message_400(self, session, auth_headers):
        r = session.post(
            f"{API}/docs/react/chat",
            json={"session_id": "s2", "message": "   "},
            headers=auth_headers,
            timeout=10,
        )
        assert r.status_code == 400
