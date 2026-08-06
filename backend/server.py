"""DocsBox backend — JWT auth, docs catalog, favorites, recently viewed, and RAG chat."""
import os
import re
import uuid
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, EmailStr
import bcrypt
import jwt

from docs_data import DOCS

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# ---------- config ----------
MONGO_URL = os.environ['MONGO_URL']
DB_NAME = os.environ['DB_NAME']
JWT_SECRET = os.environ['JWT_SECRET']
JWT_ALGORITHM = os.environ.get('JWT_ALGORITHM', 'HS256')
JWT_EXPIRE_MINUTES = int(os.environ.get('JWT_EXPIRE_MINUTES', '10080'))
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s %(message)s')
logger = logging.getLogger("docsbox")

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

app = FastAPI(title="DocsBox API")
api = APIRouter(prefix="/api")
bearer = HTTPBearer(auto_error=False)

# ---------- models ----------
class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    name: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: str
    email: str
    name: Optional[str] = None

class AuthResponse(BaseModel):
    token: str
    user: UserOut

class SectionOut(BaseModel):
    id: str
    title: str
    content: str
    source_url: Optional[str] = None

class DocCardOut(BaseModel):
    slug: str
    name: str
    category: str
    category_label: str
    tab_label: str
    tab_color: str
    logo_url: str
    description: str
    tag: str

class DocFullOut(DocCardOut):
    source_url: str
    sections: List[SectionOut]

class FavoriteRequest(BaseModel):
    slug: str

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatSourceOut(BaseModel):
    section_id: str
    section_title: str

class ChatMessageOut(BaseModel):
    id: str
    role: str
    content: str
    source: Optional[ChatSourceOut] = None
    created_at: datetime

class ChatResponse(BaseModel):
    messages: List[ChatMessageOut]

# ---------- helpers ----------
def now() -> datetime:
    return datetime.now(timezone.utc)

def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

def create_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "iat": int(now().timestamp()),
        "exp": int((now() + timedelta(minutes=JWT_EXPIRE_MINUTES)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer)) -> dict:
    if not creds:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = await db.users.find_one({"id": user_id}, {"_id": 0, "password_hash": 0})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def doc_card(doc: dict) -> dict:
    return {
        "slug": doc["slug"],
        "name": doc["name"],
        "category": doc["category"],
        "category_label": doc["category_label"],
        "tab_label": doc["tab_label"],
        "tab_color": doc["tab_color"],
        "logo_url": doc["logo_url"],
        "description": doc["description"],
        "tag": doc["tag"],
    }

DOCS_BY_SLUG = {d["slug"]: d for d in DOCS}

# ---------- routes: auth ----------
@api.get("/")
async def root():
    return {"service": "DocsBox", "docs": len(DOCS)}

@api.post("/auth/signup", response_model=AuthResponse)
async def signup(payload: SignupRequest):
    email = payload.email.lower().strip()
    existing = await db.users.find_one({"email": email})
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "email": email,
        "name": payload.name or email.split("@")[0],
        "password_hash": hash_password(payload.password),
        "created_at": now(),
    }
    await db.users.insert_one(user_doc)
    token = create_token(user_id)
    return AuthResponse(
        token=token,
        user=UserOut(id=user_id, email=email, name=user_doc["name"]),
    )

@api.post("/auth/login", response_model=AuthResponse)
async def login(payload: LoginRequest):
    email = payload.email.lower().strip()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(user["id"])
    return AuthResponse(
        token=token,
        user=UserOut(id=user["id"], email=user["email"], name=user.get("name")),
    )

@api.get("/auth/me", response_model=UserOut)
async def me(user: dict = Depends(get_current_user)):
    return UserOut(id=user["id"], email=user["email"], name=user.get("name"))

# ---------- routes: docs ----------
@api.get("/docs", response_model=List[DocCardOut])
async def list_docs():
    return [DocCardOut(**doc_card(d)) for d in DOCS]

@api.get("/docs/{slug}", response_model=DocFullOut)
async def get_doc(slug: str, user: dict = Depends(get_current_user)):
    doc = DOCS_BY_SLUG.get(slug)
    if not doc:
        raise HTTPException(status_code=404, detail="Doc not found")
    # Track recently viewed
    await db.user_activity.update_one(
        {"user_id": user["id"], "slug": slug},
        {"$set": {"user_id": user["id"], "slug": slug, "viewed_at": now()}},
        upsert=True,
    )
    return DocFullOut(
        **doc_card(doc),
        source_url=doc["source_url"],
        sections=[SectionOut(**s) for s in doc["sections"]],
    )

@api.get("/recent", response_model=List[DocCardOut])
async def recent(user: dict = Depends(get_current_user)):
    cursor = db.user_activity.find(
        {"user_id": user["id"]}, {"_id": 0}
    ).sort("viewed_at", -1).limit(8)
    items = await cursor.to_list(length=8)
    out: List[DocCardOut] = []
    for it in items:
        d = DOCS_BY_SLUG.get(it["slug"])
        if d:
            out.append(DocCardOut(**doc_card(d)))
    return out

@api.get("/favorites", response_model=List[DocCardOut])
async def favorites(user: dict = Depends(get_current_user)):
    cursor = db.favorites.find(
        {"user_id": user["id"]}, {"_id": 0}
    ).sort("created_at", -1)
    items = await cursor.to_list(length=100)
    out: List[DocCardOut] = []
    for it in items:
        d = DOCS_BY_SLUG.get(it["slug"])
        if d:
            out.append(DocCardOut(**doc_card(d)))
    return out

@api.get("/favorites/slugs", response_model=List[str])
async def favorite_slugs(user: dict = Depends(get_current_user)):
    cursor = db.favorites.find({"user_id": user["id"]}, {"_id": 0, "slug": 1})
    items = await cursor.to_list(length=200)
    return [it["slug"] for it in items]

@api.post("/favorites")
async def add_favorite(payload: FavoriteRequest, user: dict = Depends(get_current_user)):
    if payload.slug not in DOCS_BY_SLUG:
        raise HTTPException(status_code=404, detail="Doc not found")
    await db.favorites.update_one(
        {"user_id": user["id"], "slug": payload.slug},
        {"$setOnInsert": {"user_id": user["id"], "slug": payload.slug, "created_at": now()}},
        upsert=True,
    )
    return {"ok": True, "slug": payload.slug}

@api.delete("/favorites/{slug}")
async def remove_favorite(slug: str, user: dict = Depends(get_current_user)):
    await db.favorites.delete_one({"user_id": user["id"], "slug": slug})
    return {"ok": True, "slug": slug}

# ---------- RAG chat ----------
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "to", "of", "in", "on", "for", "and", "or", "but", "with", "as", "at",
    "by", "from", "how", "do", "does", "did", "i", "you", "it", "this", "that",
    "these", "those", "my", "your", "we", "they", "what", "why", "when", "where",
    "which", "who", "can", "will", "would", "should", "could", "have", "has",
    "had", "not", "no", "if", "so", "just", "about",
}

def tokenize(text: str) -> List[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t and t not in STOPWORDS]

def rank_sections(question: str, doc: dict, top_k: int = 3) -> List[dict]:
    q_tokens = set(tokenize(question))
    if not q_tokens:
        return doc["sections"][:top_k]
    scored = []
    for section in doc["sections"]:
        blob = f"{section['title']} {section['content']}"
        s_tokens = tokenize(blob)
        s_set = set(s_tokens)
        overlap = q_tokens & s_set
        # Weight title matches heavier
        title_tokens = set(tokenize(section["title"]))
        title_boost = len(q_tokens & title_tokens) * 3
        score = len(overlap) + title_boost
        scored.append((score, section))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [s for score, s in scored if score > 0][:top_k]
    if not top:
        top = [s for _, s in scored[:top_k]]
    return top

async def call_claude(system: str, session_id: str, user_message: str) -> str:
    """Call Claude Sonnet 4.5 via emergentintegrations. Fresh chat per turn (we prepend all context in the message)."""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=session_id,
        system_message=system,
    ).with_model("anthropic", "claude-sonnet-4-5-20250929")
    response = await chat.send_message(UserMessage(text=user_message))
    return response if isinstance(response, str) else str(response)

@api.get("/docs/{slug}/chat", response_model=ChatResponse)
async def get_chat_history(slug: str, session_id: str, user: dict = Depends(get_current_user)):
    if slug not in DOCS_BY_SLUG:
        raise HTTPException(status_code=404, detail="Doc not found")
    cursor = db.chat_messages.find(
        {"user_id": user["id"], "slug": slug, "session_id": session_id},
        {"_id": 0},
    ).sort("created_at", 1)
    items = await cursor.to_list(length=500)
    return ChatResponse(messages=[ChatMessageOut(**m) for m in items])

@api.post("/docs/{slug}/chat", response_model=ChatMessageOut)
async def post_chat(slug: str, payload: ChatRequest, user: dict = Depends(get_current_user)):
    doc = DOCS_BY_SLUG.get(slug)
    if not doc:
        raise HTTPException(status_code=404, detail="Doc not found")
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Empty message")

    # Save user message
    user_msg = {
        "id": str(uuid.uuid4()),
        "user_id": user["id"],
        "slug": slug,
        "session_id": payload.session_id,
        "role": "user",
        "content": payload.message.strip(),
        "source": None,
        "created_at": now(),
    }
    await db.chat_messages.insert_one(dict(user_msg))

    # Retrieve relevant sections
    top_sections = rank_sections(payload.message, doc, top_k=3)
    primary = top_sections[0] if top_sections else None
    context_blob = "\n\n---\n\n".join(
        f"### Section: {s['title']} (id: {s['id']})\n{s['content']}" for s in top_sections
    )

    system = (
        f"You are DocsBox AI — an assistant that answers questions strictly using the provided "
        f"excerpts from the '{doc['name']}' documentation. "
        f"Give clear, plain-language answers. Prefer 2-5 sentences. "
        f"Use short code blocks only when they clarify. "
        f"If the excerpts do not contain the answer, say so briefly instead of guessing. "
        f"Never invent APIs or version numbers not in the excerpts."
    )
    user_prompt = (
        f"Documentation: {doc['name']} ({doc['tag']})\n\n"
        f"Relevant excerpts:\n{context_blob}\n\n"
        f"User question: {payload.message.strip()}\n\n"
        f"Answer using only the excerpts above."
    )

    try:
        answer = await call_claude(system, payload.session_id, user_prompt)
    except Exception as e:
        logger.exception("LLM call failed")
        answer = (
            "I couldn't reach the AI service right now. Here's what the docs say about your "
            f"question:\n\n{primary['content'] if primary else 'No relevant section found.'}"
        )

    ai_msg = {
        "id": str(uuid.uuid4()),
        "user_id": user["id"],
        "slug": slug,
        "session_id": payload.session_id,
        "role": "assistant",
        "content": answer,
        "source": (
            {"section_id": primary["id"], "section_title": primary["title"]}
            if primary else None
        ),
        "created_at": now(),
    }
    await db.chat_messages.insert_one(dict(ai_msg))
    return ChatMessageOut(**{k: v for k, v in ai_msg.items() if k != "user_id"})

# ---------- app wiring ----------
app.include_router(api)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
