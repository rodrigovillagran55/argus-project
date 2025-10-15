from pathlib import Path
from typing import Set

WL_FILE = Path("whitelist.txt")

def load_whitelist() -> Set[str]:
    if not WL_FILE.exists():
        return set()
    return {line.strip() for line in WL_FILE.read_text(encoding="utf-8").splitlines() if line.strip()}

def add_to_whitelist(ip: str) -> None:
    wl = load_whitelist()
    if ip not in wl:
        with WL_FILE.open("a", encoding="utf-8") as f:
            f.write(ip + "\n")

def remove_from_whitelist(ip: str) -> None:
    wl = load_whitelist()
    if ip in wl:
        wl.remove(ip)
        WL_FILE.write_text("\n".join(sorted(wl)) + "\n", encoding="utf-8")
