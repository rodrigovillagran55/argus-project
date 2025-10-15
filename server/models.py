from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash: str
    role: str = Field(default="VIEWER")  # ADMIN | OPERATOR | VIEWER
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Agent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    agent_id: str = Field(index=True, unique=True)
    hostname: str
    ip: str
    last_seen: datetime = Field(default_factory=datetime.utcnow)
    online: bool = Field(default=False)

class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ts: datetime = Field(default_factory=datetime.utcnow)
    actor: str
    action: str
    target: str
    details: str = ""
    hash_prev: str = ""
    hash_curr: str = ""

class Command(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ts: datetime = Field(default_factory=datetime.utcnow)
    agent_id: str
    type: str  # BLOCK_IP | UNBLOCK_IP | ADD_WHITELIST | REMOVE_WHITELIST
    payload: str
    status: str = "QUEUED"  # QUEUED | SENT | ACK | ERROR
