from ping3 import ping
import threading
import time

class PingMonitor:
    def __init__(self, callback, host="8.8.8.8", interval=1):
        self.callback = callback # Function to call with ping value
        self.host = host
        self.interval = interval
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()

    def _monitor_loop(self):
        while self.running:
            try:
                latency = ping(self.host, unit='ms')
                if latency is None:
                    # Timeout
                    self.callback(-1)
                else:
                    self.callback(round(latency))
            except Exception as e:
                print(f"Ping Error: {e}")
                self.callback(-1)
            time.sleep(self.interval)
