import json
from fastapi import APIRouter, Depends, HTTPException
from .auth import require_role
from .db import get_session  # <- IMPORT CORREGIDO
from .models import Command
from .ws import hub

router = APIRouter(prefix="/api")

@router.post("/agents/{agent_id}/block")
def block_ip(agent_id: str, ip: str, _ctx: dict = Depends(require_role("ADMIN", "OPERATOR")), session = Depends(get_session)):
    ws = hub.get(agent_id)
    if not ws:
        raise HTTPException(404, "Agente offline")
    # Encolar comando en BD (útil para auditoría / reintentos)
    cmd = Command(agent_id=agent_id, type="BLOCK_IP", payload=json.dumps({"ip": ip}))
    session.add(cmd); session.commit()
    # (Opcional) aquí podrías hacer push por ws.send_json({...})
    return {"queued": True, "command_id": cmd.id}

@router.post("/agents/{agent_id}/whitelist")
def add_whitelist(agent_id: str, ip: str, _ctx: dict = Depends(require_role("ADMIN", "OPERATOR")), session = Depends(get_session)):
    ws = hub.get(agent_id)
    if not ws:
        raise HTTPException(404, "Agente offline")
    cmd = Command(agent_id=agent_id, type="ADD_WHITELIST", payload=json.dumps({"ip": ip}))
    session.add(cmd); session.commit()
    return {"queued": True, "command_id": cmd.id}
