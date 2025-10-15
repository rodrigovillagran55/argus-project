import logging

log = logging.getLogger("argus.firewall.mac")

class MacFirewall:
    def __init__(self, prefix: str = "ARGUS Block"):
        self.prefix = prefix

    def block_ip(self, ip: str) -> bool:
        log.warning("Bloqueo en macOS no implementado aún (Fase 2)")
        return False

    def unblock_ip(self, ip: str) -> bool:
        log.warning("Desbloqueo en macOS no implementado aún (Fase 2)")
        return False

    def clear_rules(self) -> bool:
        log.warning("Limpiar reglas en macOS no implementado aún (Fase 2)")
        return False
