import subprocess
import threading
import time

SCRIPTS = ["lotl_trap.py", "port_trap.py", "honeyfile_alert.py"]
COWRIE_DIR = "/home/abinav/deception_project/cowrie"

def start_cowrie():
    print(" Starting Cowrie...")
    result = subprocess.run( ["./bin/cowrie", "start"], cwd=COWRIE_DIR,)
    if result.returncode == 0:
        print(" Cowrie started successfully.\n")
    else:
         print(f" Failed to start Cowrie. Check manually\n")

def run_script(script_name):
    print(f"▶ Starting {script_name}...")
    subprocess.run( ["python3", script_name])
           
def main():
    print("Injecting honeyfiles...")
    subprocess.run(["python3", "inject_honeyfiles.py"])

    # Step 1: Start Cowrie
    start_cowrie()
    time.sleep(2)

    # Step 2: Start all detection scripts in background threads
    threads = []
    for script in SCRIPTS:
        t = threading.Thread(target=run_script, args=(script,))
        t.start()
        threads.append(t)
        time.sleep(1)

    # Wait for all threads to complete
    for t in threads:
        t.join()

if __name__ == "__main__":  # Fixed this line
    main()
