from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel, select
from .settings import Settings
from . import models
from .auth import make_token, verify_pw
from .db import engine, get_session  # <- ahora tomamos engine y sesión desde db.py
from . import ws as ws_router
from . import commands as cmd_router

app = FastAPI(title="ARGUS Server")

# CORS para el dashboard (React/Vue)
app.add_middleware(
    CORSMiddleware,
    allow_origins=Settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.on_event("startup")
def on_startup():
    # Crea tablas si no existen
    SQLModel.metadata.create_all(engine)

# Endpoint mínimo de login (JWT)
@app.post("/auth/login")
def login(username: str, password: str, s = Depends(get_session)):
    u = s.exec(select(models.User).where(models.User.username == username)).first()
    if not u or not verify_pw(password, u.password_hash):
        return {"ok": False}
    return {"ok": True, "token": make_token(u.username, u.role)}

# Rutas: WebSocket + API de comandos
app.include_router(ws_router.router)
app.include_router(cmd_router.router)
