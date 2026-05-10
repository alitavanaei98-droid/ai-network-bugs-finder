import socket
import pickle
import threading
from worm_core import ExperienceDB   # اگر نیاز باشد

class SwarmModule:
    def __init__(self, config, memory):
        self.config = config
        self.memory = memory
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.bind(('', self.config.SWARM_PORT))
        threading.Thread(target=self.listen, daemon=True).start()
    
    def listen(self):
        while True:
            data, addr = self.sock.recvfrom(4096)
            try:
                exp = pickle.loads(data)
                # ذخیره تجربه دریافتی در حافظه محلی
                self.memory.store_experience(exp['sig'], exp['action'], exp['reward'], "from_swarm")
            except:
                pass
    
    def exchange_experiences(self):
        """پخش کردن بهترین تجربیات خود در شبکه"""
        best_exps = self.memory.get_all_experiences(5)
        for exp in best_exps:
            msg = pickle.dumps({'sig': exp[0], 'action': exp[1], 'reward': exp[2]})
            self.sock.sendto(msg, (self.config.SWARM_DISCOVERY_ADDR, self.config.SWARM_PORT))