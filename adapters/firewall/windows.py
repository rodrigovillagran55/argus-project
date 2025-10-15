import subprocess
import logging

log = logging.getLogger("argus.firewall.windows")

class WindowsFirewall:
    def __init__(self, prefix: str = "ARGUS Block"):
        self.prefix = prefix

    def _run(self, cmd: str) -> bool:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if p.returncode != 0:
            log.error("CMD FAIL: %s\n%s", cmd, p.stderr.strip())
            return False
        if p.stdout.strip():
            log.debug("%s", p.stdout.strip())
        return True

    def _rule_name(self, ip: str, direction: str) -> str:
        return f"{self.prefix} {direction} {ip}"

    def _firewall_is_on(self) -> bool:
        try:
            p = subprocess.run("netsh advfirewall show allprofiles",
                               shell=True, capture_output=True, text=True)
            out = p.stdout.upper()
            return ("STATE                                 ON" in out) or ("ESTADO                                 ACTIVADO" in out)
        except Exception as e:
            log.exception("No se pudo verificar firewall: %s", e)
            return False

    def _ensure_firewall_on(self) -> bool:
        if self._firewall_is_on():
            return True
        log.info("Activando Firewall de Windows…")
        if not self._run("netsh advfirewall set allprofiles state on"):
            log.warning("No se pudo activar el firewall automáticamente")
            return False
        return self._firewall_is_on()

    def block_ip(self, ip: str) -> bool:
        if not self._ensure_firewall_on():
            return False
        cmds = [
            f'netsh advfirewall firewall add rule name="{self._rule_name(ip, "IN")}"  dir=in  action=block remoteip={ip}',
            f'netsh advfirewall firewall add rule name="{self._rule_name(ip, "OUT")}" dir=out action=block remoteip={ip}',
        ]
        ok = all(self._run(c) for c in cmds)
        if ok:
            log.info("IP %s bloqueada (IN/OUT)", ip)
        return ok

    def unblock_ip(self, ip: str) -> bool:
        cmds = [
            f'netsh advfirewall firewall delete rule name="{self._rule_name(ip, "IN")}"',
            f'netsh advfirewall firewall delete rule name="{self._rule_name(ip, "OUT")}"',
        ]
        ok = all(self._run(c) for c in cmds)
        if ok:
            log.info("IP %s desbloqueada (IN/OUT)", ip)
        return ok

    def clear_rules(self) -> bool:
        p = subprocess.run('netsh advfirewall firewall show rule name=all',
                           shell=True, capture_output=True, text=True)
        names = []
        for line in p.stdout.splitlines():
            s = line.strip().lower()
            if s.startswith("rule name:") or s.startswith("nombre de regla:"):
                name = line.split(":", 1)[1].strip()
                if name.startswith(self.prefix):
                    names.append(name)
        if not names:
            log.info("No hay reglas ARGUS para limpiar")
            return True
        ok = True
        for n in set(names):
            ok = self._run(f'netsh advfirewall firewall delete rule name="{n}"') and ok
        if ok:
            log.info("Reglas ARGUS eliminadas")
        return ok
