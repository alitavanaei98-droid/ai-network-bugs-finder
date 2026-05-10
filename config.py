import os

class Config:
    # شبکه
    TARGET_SUBNET = "192.168.1.0/24"
    SCAN_INTERVAL = 60          # ثانیه
    
    # مدل LLM
    MODEL_NAME = "Security-SLM-Unsloth-1.5B"   # یا مسیر محلی بعد از فاین‌تیون
    USE_GPU = False              # اگر GPU ندارید
    MAX_NEW_TOKENS = 200
    TEMPERATURE = 0.7
    
    # حافظه
    DB_PATH = "memory/worm_memory.db"
    MAX_MEMORY_SIZE = 10000
    
    # یادگیری تقویتی
    REWARD_SUCCESS = 100
    REWARD_FAILURE = -10
    REWARD_BYPASS_FIREWALL = 50
    REWARD_CRASH = -200
    
    # ارتباط Swarm
    SWARM_PORT = 31337
    SWARM_DISCOVERY_ADDR = "255.255.255.255"
    
    # مخفی‌سازی
    FAKE_PROCESS_NAME = "svchost.exe"  # Windows
    # FAKE_PROCESS_NAME = "kworker"    # Linux
    SLEEP_JITTER = (30, 300)           # ثانیه
    
    # Metasploit RPC
    MSF_RPC_HOST = "127.0.0.1"
    MSF_RPC_PORT = 55553
    MSF_RPC_USER = "msf"
    MSF_RPC_PASS = "password"