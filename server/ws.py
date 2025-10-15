from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from typing import Dict
from datetime import datetime
from sqlmodel import select
from .models import Agent
from .db import get_session  # <- IMPORT CORREGIDO

router = APIRouter()

class Hub:
    def __init__(self):
        self.agents: Dict[str, WebSocket] = {}

    async def register(self, agent_id: str, ws: WebSocket):
        self.agents[agent_id] = ws

    def get(self, agent_id: str):
        return self.agents.get(agent_id)

    def remove(self, agent_id: str):
        self.agents.pop(agent_id, None)

hub = Hub()

@router.websocket("/ws/agents/{agent_id}")
async def agent_ws(ws: WebSocket, agent_id: str, session = Depends(get_session)):
    await ws.accept()
    await hub.register(agent_id, ws)

    a = session.exec(select(Agent).where(Agent.agent_id == agent_id)).first()
    if not a:
        a = Agent(agent_id=agent_id, hostname="?", ip="?")
        session.add(a)

    a.online = True
    a.last_seen = datetime.utcnow()
    session.add(a)
    session.commit()

    try:
        while True:
            # Recibir heartbeats/metrics del agente
            _msg = await ws.receive_json()
            a.last_seen = datetime.utcnow()
            session.add(a)
            session.commit()
    except WebSocketDisconnect:
        a.online = False
        a.last_seen = datetime.utcnow()
        session.add(a)
        session.commit()
        hub.remove(agent_id)
