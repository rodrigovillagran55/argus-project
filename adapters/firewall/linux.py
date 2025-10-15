import logging

log = logging.getLogger("argus.firewall.linux")

class LinuxFirewall:
    def __init__(self, prefix: str = "ARGUS Block"):
        self.prefix = prefix

    def block_ip(self, ip: str) -> bool:
        log.warning("Bloqueo en Linux no implementado aún (Fase 2)")
        return False

    def unblock_ip(self, ip: str) -> bool:
        log.warning("Desbloqueo en Linux no implementado aún (Fase 2)")
        return False

    def clear_rules(self) -> bool:
        log.warning("Limpiar reglas en Linux no implementado aún (Fase 2)")
        return False
