import nmap
import socket
from worm_core import EnvironmentState   # تغییر: ایمپورت مطلق

class ReconModule:
    def __init__(self, config):
        self.config = config
        self.nm = nmap.PortScanner()
    
    def scan_network(self):
        targets = []
        self.nm.scan(hosts=self.config.TARGET_SUBNET, arguments='-sS -Pn -T4 --max-retries 1')
        for host in self.nm.all_hosts():
            if host == socket.gethostbyname(socket.gethostname()):
                continue  # خودمان را نادیده بگیر
            state = EnvironmentState(
                target_ip=host,
                open_ports=[],
                service_banners={},
                os_guess=self.nm[host].get('osmatch', [{}])[0].get('name', 'unknown')
            )
            if 'tcp' in self.nm[host]:
                for port, info in self.nm[host]['tcp'].items():
                    if info['state'] == 'open':
                        state.open_ports.append(port)
                        state.service_banners[port] = f"{info['name']} {info.get('product', '')} {info.get('version', '')}"
            # تشخیص فایروال: اگر پورت 443 باز نبود ولی 80 باز بود احتمال دارد
            if 443 not in state.open_ports and 80 in state.open_ports:
                state.firewall_detected = True
            pass
        return targets