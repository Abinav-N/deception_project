import socket
import threading
import requests
import time
import os
from alert_manager import send_email_alert

# 🎯 Monitored non-standard ports (excluding 2222 since Cowrie uses it)
PORTS = [
    8085, 2323, 2121, 6666, 9001, 31337, 7000, 6001,
    5005, 10001, 2223, 4444, 3333, 8888, 6969, 5432
]

# 🗂 Cowrie log path
COWRIE_LOG_PATH = "/home/abinav/deception_project/cowrie/var/log/cowrie/cowrie.log"

# 🌍 Get attacker info
def get_geo_info(ip):
    try:
        res = requests.get(f"https://ipinfo.io/{ip}/json", timeout=5)
        if res.status_code == 200:
            data = res.json()
            return f"{data.get('city', '')}, {data.get('region', '')}, {data.get('country', '')} | ISP: {data.get('org','N/A')}"
    except:
        return "Geo-IP lookup failed"
    return "Geo-IP not found"

def handle_tcp_connection(client_socket, addr, port):
    ip, source_port = addr
    geo = get_geo_info(ip)
    alert = f"[TCP] Port {port} connection from {ip}:{source_port} | Geo: {geo}"
    print(alert)
    with open("alerts.log", "a") as f:
        f.write(alert + "\n")
    try:
        send_email_alert("TCP Port Attack Detected", alert)
    except Exception as e:
        print("[EMAIL ERROR]", e)
    client_socket.send(b"Fake service - nothing here\r\n")
    client_socket.close()

def trap_tcp_port(port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(('', port))
        s.listen(5)
        print(f"[+] Listening (TCP) on port {port}")
        while True:
            client, addr = s.accept()
            threading.Thread(target=handle_tcp_connection, args=(client, addr, port), daemon=True).start()
    except OSError as e:
        print(f"[ERROR] TCP port {port}: {e}")

# 📡 UDP
def trap_udp_port(port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind(('', port))
        print(f"[+] Listening (UDP) on port {port}")
        while True:
            data, addr = s.recvfrom(1024)
            ip, source_port = addr
            geo = get_geo_info(ip)
            alert = f"[UDP] Port {port} packet from {ip}:{source_port} | Geo: {geo} | Data: {data.decode(errors='ignore')}"
            print(alert)
            with open("alerts.log", "a") as f:
                f.write(alert + "\n")
            try:
                send_email_alert("UDP Port Attack Detected", alert)
            except Exception as e:
                print("[EMAIL ERROR]", e)
    except Exception as e:
        print(f"[ERROR] UDP port {port}: {e}")

# 🛡 Cowrie log monitor (port 2222)
def monitor_cowrie_log():
    if not os.path.exists(COWRIE_LOG_PATH):
        print(f"[ERROR] Cowrie log not found at: {COWRIE_LOG_PATH}")
        return

    print("[*] Watching Cowrie log for SSH access on port 2222...")
    with open(COWRIE_LOG_PATH, "r") as file:
        file.seek(0, 2)  # Move to end
        while True:
            line = file.readline()
            if not line:
                time.sleep(1)
                continue
            if "New connection:" in line or "login attempt" in line:
                print("[COWRIE DETECTED]", line.strip())
                with open("alerts.log", "a") as f:
                    f.write("[COWRIE] " + line)
                try:
                    send_email_alert("Cowrie SSH Access Detected", line.strip())
                except Exception as e:
                    print("[EMAIL ERROR]", e)

# 🚀 Start all
def start_all_traps():
    # TCP & UDP
    for port in PORTS:
        threading.Thread(target=trap_tcp_port, args=(port,), daemon=True).start()
        threading.Thread(target=trap_udp_port, args=(port,), daemon=True).start()

    # Cowrie monitor
    threading.Thread(target=monitor_cowrie_log, daemon=True).start()
# 🧠 Main
if __name__ == "__main__":
    print("[*] Starting Non-Standard Port Honeypot + Cowrie Monitor")
    start_all_traps()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[!] Exiting honeypot.")
