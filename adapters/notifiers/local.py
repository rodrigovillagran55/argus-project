import logging
from typing import Optional
try: from plyer import notification
except: notification = None

log = logging.getLogger("argus.notifier.local")
class LocalNotifier:
    def __init__(self, voice_say: Optional[callable]=None):
        self.voice_say = voice_say

    def info(self, title, message, speak=False):
        log.info("%s | %s", title, message)
        if notification: notification.notify(title=title, message=message, timeout=5)
        if speak and self.voice_say: self.voice_say(f"{title}. {message}")

    def new_device(self, ip, hostname, mac):
        self.info("ARGUS: Nuevo dispositivo", f"{ip} {hostname} {mac}", speak=True)

    def blocked(self, ip): self.info("ARGUS: IP bloqueada", ip, speak=True)
    def warning(self, msg): self.info("ARGUS: Advertencia", msg)
