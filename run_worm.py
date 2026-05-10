#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worm_core import AIWorm
from config import Config

if __name__ == "__main__":
    worm = AIWorm(Config())
    try:
        worm.run()
    except KeyboardInterrupt:
        worm.stop()
        print("\n[+] Worm stopped.")