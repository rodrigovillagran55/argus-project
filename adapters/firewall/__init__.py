import platform
from .windows import WindowsFirewall
from .linux import LinuxFirewall
from .mac import MacFirewall

FIREWALL_RULE_PREFIX = "ARGUS Block"

class FirewallAdapter:
    def __new__(cls):
        so = platform.system().lower()
        if so == "windows":
            return WindowsFirewall(prefix=FIREWALL_RULE_PREFIX)
        elif so == "linux":
            return LinuxFirewall(prefix=FIREWALL_RULE_PREFIX)
        elif so == "darwin":
            return MacFirewall(prefix=FIREWALL_RULE_PREFIX)
        else:
            raise RuntimeError(f"SO no soportado: {so}")
