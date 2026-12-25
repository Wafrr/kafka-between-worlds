import os, time, uuid, secrets
import bcrypt, jwt
from fastapi import FastAPI, Depends, HTTPException, Cookie, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

db = create_engine(os.getenv("DATABASE_URL", "sqlite:///kafka.db"))
KEY = os.getenv("JWT_SECRET") or secrets.token_hex(32)
with db.begin() as c:
    c.execute(text("CREATE TABLE IF NOT EXISTS users(username VARCHAR(20) PRIMARY KEY, password VARCHAR(100), level INT DEFAULT 0, score INT DEFAULT 0)"))
    c.execute(text("CREATE TABLE IF NOT EXISTS sessions(jti VARCHAR(36) PRIMARY KEY, username VARCHAR(20), expires INT, active INT)"))
app = FastAPI(title="Kafka API")
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("ORIGIN", "http://localhost:5173")],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def q(sql, **kw):
    with db.begin() as c:
        r = c.execute(text(sql), kw)
        return [dict(x._mapping) for x in r] if r.returns_rows else r.rowcount

class Creds(BaseModel):
    username: str = Field(min_length=3, max_length=20, pattern=r"^\w+$")
    password: str = Field(min_length=8, max_length=72)

class Progress(BaseModel):
    level: int = Field(ge=1, le=4)
    health: int = Field(ge=1, le=3)
    seconds: int = Field(ge=3, le=36000)

def token(user, kind, life, jti):
    return jwt.encode({"sub": user, "type": kind, "jti": jti, "exp": int(time.time()) + life}, KEY, "HS256")

def decode(value, kind):
    try:
        data = jwt.decode(value or "", KEY, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid token")
    if data["type"] != kind:
        raise HTTPException(401, "Invalid token")
    return data

def issue(user, res):
    jti = str(uuid.uuid4())
    q("INSERT INTO sessions VALUES(:j,:u,:e,1)", j=jti, u=user, e=int(time.time()) + 604800)
    res.set_cookie("refresh", token(user, "refresh", 604800, jti), httponly=True, samesite="lax", max_age=604800)
    return {"access_token": token(user, "access", 600, jti)}

def current(authorization: str = Header("")):
    d = decode(authorization.removeprefix("Bearer "), "access")
    if not q("SELECT 1 AS ok FROM sessions WHERE jti=:j AND active=1", j=d["jti"]):
        raise HTTPException(401, "Session revoked")
    return d["sub"]

@app.post("/api/auth/register", status_code=201)
def register(b: Creds, res: Response):
    try:
        q("INSERT INTO users(username,password) VALUES(:u,:p)", u=b.username,
          p=bcrypt.hashpw(b.password.encode()[:72], bcrypt.gensalt()).decode())
    except IntegrityError:
        raise HTTPException(409, "Username taken")
    return issue(b.username, res)

@app.post("/api/auth/login")
def login(b: Creds, res: Response):
    u = q("SELECT password FROM users WHERE username=:u", u=b.username)
    if not u or not bcrypt.checkpw(b.password.encode()[:72], u[0]["password"].encode()):
        raise HTTPException(401, "Wrong login or password")
    return issue(b.username, res)

@app.post("/api/auth/refresh")
def refresh(res: Response, refresh: str = Cookie(None)):
    d = decode(refresh, "refresh")
    if not q("UPDATE sessions SET active=0 WHERE jti=:j AND active=1", j=d["jti"]):
        raise HTTPException(401, "Session revoked")
    return issue(d["sub"], res)

@app.post("/api/auth/logout")
def logout(res: Response, refresh: str = Cookie(None)):
    q("UPDATE sessions SET active=0 WHERE jti=:j", j=decode(refresh, "refresh")["jti"])
    res.delete_cookie("refresh")
    return {"ok": True}

@app.get("/api/progress")
def get_progress(user=Depends(current)):
    return q("SELECT level,score FROM users WHERE username=:u", u=user)[0]

@app.put("/api/progress")
def put_progress(b: Progress, user=Depends(current)):
    if b.level > get_progress(user)["level"] + 1:
        raise HTTPException(400, "Level skipped")
    score = b.level * 1000 + b.health * 100 + max(0, 600 - b.seconds)
    q("UPDATE users SET level=CASE WHEN level>:l THEN level ELSE :l END, score=CASE WHEN score>:s THEN score ELSE :s END WHERE username=:u", l=b.level, s=score, u=user)
    return get_progress(user)

@app.get("/api/leaderboard")
def leaderboard():
    return q("SELECT username,score FROM users ORDER BY score DESC LIMIT 10")
