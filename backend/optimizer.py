import os
import subprocess
import winreg
import sys
import ctypes

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def flush_dns():
    try:
        subprocess.run(["ipconfig", "/flushdns"], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
        return True, "DNS cache flushed."
    except Exception as e:
        return False, f"Error flushing DNS: {e}"

def reset_winsock():
    try:
        subprocess.run(["netsh", "winsock", "reset"], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
        return True, "Winsock reset. Please restart computer for changes to take effect."
    except Exception as e:
        return False, f"Error resetting Winsock: {e}"

def apply_tcp_tweaks():
    if not is_admin():
        return False, "Administrator privileges required."

    try:
        # TCP Registry Tweaks
        tcp_params_key = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters"
        interfaces_key = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces"

        # Apply Global TCP Params
        with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, tcp_params_key) as key:
             winreg.SetValueEx(key, "GlobalMaxTcpWindowSize", 0, winreg.REG_DWORD, 65535)

        # Apply to all interfaces
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, interfaces_key, 0, winreg.KEY_READ) as key:
                num_subkeys = winreg.QueryInfoKey(key)[0]
                for i in range(num_subkeys):
                    subkey_name = winreg.EnumKey(key, i)
                    try:
                        with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, f"{interfaces_key}\\{subkey_name}") as subkey:
                            winreg.SetValueEx(subkey, "TcpAckFrequency", 0, winreg.REG_DWORD, 1)
                            winreg.SetValueEx(subkey, "TCPNoDelay", 0, winreg.REG_DWORD, 1)
                    except Exception as e:
                        print(f"Skipping interface {subkey_name}: {e}")
        except Exception as e:
            print(f"Error accessing interfaces: {e}")

        # Disable Network Throttling
        multimedia_key = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile"
        with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, multimedia_key) as key:
            winreg.SetValueEx(key, "NetworkThrottlingIndex", 0, winreg.REG_DWORD, 0xFFFFFFFF)

        return True, "TCP Optimizations Applied."
    except Exception as e:
        return False, f"Registry Error: {e}"
