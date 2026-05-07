import time
import os
import glob
import re
from collections import defaultdict
from alert_manager import send_email_alert

# ✅ Cowrie log path
LOG_DIR = "/home/abinav/deception_project/cowrie/var/log/cowrie"
LOTL_PATTERNS = [
    r"wget\s+http[s]?://",
    r"curl\s+http[s]?://",
    r"powershell\s+-[eEcC]",
    r"(nc|netcat)\s",
    r"scp\s",
    r"Invoke-WebRequest",
    r"\|", r";", r"&&"  # Chained commands
]

# Track session ID to IP mappings
session_ip_map = {}
alert_counts = defaultdict(int)  # IP -> count
email_threshold = 3  # Send email after this many hits per IP

# Get latest active Cowrie log
def get_latest_log_file():
    logs = sorted(glob.glob(f"{LOG_DIR}/cowrie.log*"), key=os.path.getmtime, reverse=True)
    return logs[0] if logs else None

def monitor_lotl():
    print("[*] LOTL Trap monitoring active...")
    seen_lines = set()

    while True:
        log_path = get_latest_log_file()
        if not log_path:
            print("[ERROR] No Cowrie log files found.")
            time.sleep(5)
            continue

        try:
            with open(log_path, "r") as f:
                f.seek(0, os.SEEK_END)

                while True:
                    line = f.readline()
                    if not line:
                        time.sleep(0.5)
                        continue

                    if line in seen_lines:
                        continue
                        seen_lines.add(line)

                    # Track session and IP
                    if "New connection:" in line and "session:" in line:
                        try:
                            ip = line.split("New connection:")[1].split(",")[0].strip("() ").split("'")[1]
                            session_id = line.split("session:")[1].strip()
                            session_ip_map[session_id] = ip
                        except:
                            pass

                    # LOTL command detection
                    if "CMD:" in line:
                        if any(re.search(p, line.lower()) for p in LOTL_PATTERNS):
                            session_id = line.split("session:")[-1].strip() if "session:" in line else "unknown"
                            ip = session_ip_map.get(session_id, "unknown")

                            alert = f"[LOTL DETECTED] Session: {session_id} | IP: {ip} | Command: {line.strip()}"
                            print(alert)

                            # Write to both logs
                            with open("alerts.log", "a") as f1, open("lotl_alerts.log", "a") as f2:
                                f1.write(alert + "\n")
                                f2.write(alert + "\n")
                                alert_counts[ip] += 1
                            if alert_counts[ip] == email_threshold:
                                try:
                                    send_email_alert("LOTL Attack Detected", f"{ip} has executed {email_threshold} suspicious commands.\nLast: {line.strip()}") 
                                except Exception as e:
                                    print("[EMAIL ERROR]", e)

        except FileNotFoundError:
            print("[!] Log rotated, reloading...")
            time.sleep(1)
        except Exception as e:
            print("[ERROR]", e)
            time.sleep(2)

if __name__ == "__main__":
    try:
    	monitor_lotl()
    except KeyboardInterrupt:
        print("\n[!] LOTL monitor stopped.")
