import customtkinter as ctk
import threading
import sys
import os
from backend.monitor import PingMonitor
from backend.optimizer import flush_dns, reset_winsock, apply_tcp_tweaks, is_admin
import pystray
from PIL import Image, ImageDraw

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Pingist - Valorant Optimizer")
        self.geometry("400x500")
        self.resizable(False, False)
        
        # Admin Check
        if not is_admin():
            self.title("Pingist (READ ONLY - Run as Admin for Optimizations)")

        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 1, 2, 3), weight=1)

        # Header
        self.header_label = ctk.CTkLabel(self, text="PINGIST", font=("Roboto Medium", 24))
        self.header_label.grid(row=0, column=0, pady=20, sticky="ew")

        # Ping Display (Circular placeholder style)
        self.ping_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.ping_frame.grid(row=1, column=0, pady=10)
        
        self.ping_label = ctk.CTkLabel(self.ping_frame, text="--", font=("Roboto", 60, "bold"), text_color="#2CC985")
        self.ping_label.pack()
        
        self.ms_label = ctk.CTkLabel(self.ping_frame, text="ms", font=("Roboto", 16))
        self.ms_label.pack()

        # Controls
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        self.controls_frame.grid_columnconfigure((0, 1), weight=1)

        self.optimize_btn = ctk.CTkButton(self.controls_frame, text="OPTIMIZE NETWORK", command=self.run_optimization, height=40, fg_color="#FF4655", hover_color="#C23541") # Valorant Red
        self.optimize_btn.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.dns_btn = ctk.CTkButton(self.controls_frame, text="Flush DNS", command=self.run_dns, fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"))
        self.dns_btn.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

        self.winsock_btn = ctk.CTkButton(self.controls_frame, text="Reset Winsock", command=self.run_winsock, fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"))
        self.winsock_btn.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        # Status Bar
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="gray")
        self.status_label.grid(row=3, column=0, pady=10)

        # Monitor
        self.monitor = PingMonitor(self.update_ping)
        self.monitor.start()

        # System Tray logic
        self.protocol('WM_DELETE_WINDOW', self.minimize_to_tray)

    def update_ping(self, ping_value):
        color = "#2CC985" # Good (Green)
        if ping_value > 50: color = "#FFC857" # Warning (Yellow)
        if ping_value > 100 or ping_value == -1: color = "#FF4655" # Bad (Red)
        
        text = str(ping_value) if ping_value != -1 else "TIMEOUT"
        self.ping_label.configure(text=text, text_color=color)

    def run_optimization(self):
        if not is_admin():
            self.status_label.configure(text="Error: Run as Admin!", text_color="#FF4655")
            return
        
        self.status_label.configure(text="Applying Registry Tweaks...", text_color="#FFC857")
        self.update() # Force UI refresh
        
        success, msg = apply_tcp_tweaks()
        if success:
            self.status_label.configure(text=msg, text_color="#2CC985")
        else:
            self.status_label.configure(text=f"Error: {msg}", text_color="#FF4655")

    def run_dns(self):
        success, msg = flush_dns()
        color = "#2CC985" if success else "#FF4655"
        self.status_label.configure(text=msg, text_color=color)

    def run_winsock(self):
        success, msg = reset_winsock()
        color = "#2CC985" if success else "#FF4655"
        self.status_label.configure(text=msg, text_color=color)

    def minimize_to_tray(self):
        self.withdraw()
        image = Image.new('RGB', (64, 64), color = (255, 70, 85))
        d = ImageDraw.Draw(image)
        d.rectangle((16, 16, 48, 48), fill=(255, 255, 255))
        
        menu = (pystray.MenuItem('Show', self.show_window), pystray.MenuItem('Quit', self.quit_app))
        self.icon = pystray.Icon("name", image, "Pingist", menu)
        threading.Thread(target=self.icon.run, daemon=True).start()

    def show_window(self, icon, item):
        self.icon.stop()
        self.after(0, self.deiconify)

    def quit_app(self, icon, item):
        self.icon.stop()
        self.monitor.stop()
        self.quit()

if __name__ == "__main__":
    app = App()
    app.mainloop()
