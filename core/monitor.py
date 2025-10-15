import logging, platform, socket, subprocess
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Optional
from scapy.all import ARP, Ether, srp, conf  # type: ignore
from manuf import manuf

log = logging.getLogger("argus.core.monitor")
parser = manuf.MacParser()

class NetworkMonitor:
    def __init__(self, cidr: str, max_workers: int = 50):
        self.cidr = cidr
        self.max_workers = max_workers

    def _reverse_dns(self, ip: str) -> str:
        try: return socket.gethostbyaddr(ip)[0]
        except Exception: return "Desconocido"

    def _scan_ip(self, ip: str) -> Optional[Dict[str, str]]:
        try:
            arp = ARP(pdst=ip)
            broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
            ans = srp(broadcast/arp, timeout=2, verbose=False)[0]
            if ans:
                mac = ans[0][1].hwsrc
                return {"ip": ip, "hostname": self._reverse_dns(ip), "mac": mac, "vendor": parser.get_manuf(mac) or "Desconocido"}
        except Exception:
            cmd = ["ping","-n","1","-w","500",ip] if platform.system().lower()=="windows" else ["ping","-c","1","-W","1",ip]
            if subprocess.call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)==0:
                return {"ip": ip, "hostname": self._reverse_dns(ip), "mac": "?", "vendor": "?"}
        return None

    def scan_range(self, base_subnet: str) -> Dict[str, Dict[str, str]]:
        devices = {}
        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            futures = [ex.submit(self._scan_ip, f"{base_subnet}{i}") for i in range(1,255)]
            for fu in futures:
                r = fu.result()
                if r: devices[r["ip"]] = r
        log.info("Detectados %d dispositivos", len(devices))
        return devices

    @staticmethod
    def summarize(devices: Dict[str, Dict[str, str]], whitelist: set[str]) -> str:
        total = len(devices)
        autorizados = sum(1 for ip in devices if ip in whitelist)
        return f"Dispositivos totales: {total}, Autorizados: {autorizados}, No autorizados: {total-autorizados}"
