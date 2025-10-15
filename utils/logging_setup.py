import logging
import os
from datetime import datetime

_DEF_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

def setup_logging(level: str = "INFO"):
    os.makedirs("logs", exist_ok=True)
    logfile = os.path.join("logs", f"argus_{datetime.now().strftime('%Y%m%d')}.log")

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format=_DEF_FORMAT,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(logfile, encoding="utf-8")
        ],
        force=True,
    )
    logging.getLogger(__name__).info("Logging configurado. Nivel=%s", level)
