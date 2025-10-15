from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .settings import Settings

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
http_bearer = HTTPBearer()
ALGO = "HS256"

def hash_pw(p: str) -> str:
    return pwd.hash(p)

def verify_pw(p: str, h: str) -> bool:
    return pwd.verify(p, h)

def make_token(username: str, role: str) -> str:
    exp = datetime.utcnow() + timedelta(minutes=Settings.JWT_EXPIRE_MIN)
    return jwt.encode({"sub": username, "role": role, "exp": exp}, Settings.SECRET, algorithm=ALGO)

def get_current(token: HTTPAuthorizationCredentials = Depends(http_bearer)):
    try:
        data = jwt.decode(token.credentials, Settings.SECRET, algorithms=[ALGO])
        return {"user": data["sub"], "role": data.get("role", "VIEWER")}
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

def require_role(*roles):
    def dep(ctx=Depends(get_current)):
        if ctx["role"] not in roles:
            raise HTTPException(403, "Forbidden")
        return ctx
    return dep
