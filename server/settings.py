from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    SECRET = os.getenv("ARGUS_SERVER_SECRET", "dev-secret")
    DB_URL = os.getenv("ARGUS_DB_URL", "sqlite:///./argus.db")
    REDIS_URL = os.getenv("ARGUS_REDIS_URL", "redis://localhost:6379/0")
    JWT_EXPIRE_MIN = int(os.getenv("ARGUS_JWT_EXPIRE_MIN", "60"))
    CORS_ORIGINS = [
        o.strip()
        for o in os.getenv(
            "ARGUS_CORS_ORIGINS",
            "http://localhost:5173,http://localhost:3000"
        ).split(",")
    ]
