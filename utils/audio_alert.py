import sys
import os
import time
import threading
from config import BEEP_FREQ, BEEP_DURATION, BEEP_COOLDOWN_SEC

if sys.platform == "win32":
    import winsound

    def beep():
        winsound.Beep(BEEP_FREQ, BEEP_DURATION)
else:
    def beep():
        os.system(f'play -nq -t alsa synth {BEEP_DURATION / 1000} sine {BEEP_FREQ}')

class AlertManager:
    """Thread-safe rate-limited audio alert manager."""
    def __init__(self, cooldown=BEEP_COOLDOWN_SEC):
        self.cooldown = cooldown
        self.last_alert_time = 0.0
        self._lock = threading.Lock()

    def trigger_alert(self):
        now = time.time()
        with self._lock:
            if now - self.last_alert_time >= self.cooldown:
                self.last_alert_time = now
                threading.Thread(target=beep, daemon=True).start()
                return True
        return False

# Global alert manager instance
alert_manager = AlertManager()

