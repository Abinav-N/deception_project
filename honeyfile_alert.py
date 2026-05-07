from alert_manager import send_email_alert
import time
import os
import glob

# ✅ Get the latest Cowrie log file dynamically
log_dir = "/home/abinav/deception_project/cowrie/var/log/cowrie"
log_files = sorted(glob.glob(f"{log_dir}/cowrie.log*"), key=os.path.getmtime, reverse=True)

if not log_files:
    print("[ERROR] No Cowrie log files found.")
    exit()

log_path = log_files[0]
print(f"[+] Honeyfile monitor active. Watching: {log_path}")

# ✅ Your honeyfiles
honeyfiles = ['credentials.txt', 'db_backup.sql']

try:
    with open(log_path, "r") as f:
        f.seek(0, os.SEEK_END)  # Go to end of log file for live monitoring
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            for honeyfile in honeyfiles:
                if honeyfile in line:
                    print(f"[ALERT] Honeyfile accessed: {honeyfile}")
                    send_email_alert("Honeyfile Access Detected", line)

                    with open("alerts.log", "a") as alert_log:
                        alert_log.write(f"HONEYFILE ACCESSED: {line}")

except KeyboardInterrupt:
    print("\n[!] Honeyfile monitor stopped.")
except Exception as e:
    print("[ERROR]", e)
