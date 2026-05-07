import subprocess
import os
import signal
import sys

COWRIE_DIR = "cowrie"
TRAP_SCRIPTS = ["lotl_trap.py", "port_trap.py", "honeyfile_alert.py"]

def stop_cowrie():
    print("🛑 Stopping Cowrie...")
    try:
        result = subprocess.run(
            ["./bin/cowrie", "stop"],
            cwd=COWRIE_DIR,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("✅ Cowrie stopped successfully.")
        else:
            print(f"❌ Failed to stop Cowrie. Error:\n{result.stderr}")
    except FileNotFoundError:
        print("❌ Cowrie stop script not found. Check COWRIE_DIR.")
    except Exception as e:
        print(f"❌ Unexpected error stopping Cowrie: {e}")

def kill_trap_scripts():
    print("🧼 Killing detection scripts...")
    for script in TRAP_SCRIPTS:
        try:
            # More robust process finding (handles full paths and Python versions)
            cmd = f"ps aux | grep '[p]ython3 {script}' | awk '{{print $2}}'"
            pids = subprocess.check_output(cmd, shell=True, text=True).split()
            
            if not pids:
                print(f"⚠️ {script} not running.")
                continue

            for pid in pids:
                try:
                    os.kill(int(pid), signal.SIGTERM)
                    print(f"🔪 Killed {script} (PID: {pid})")
                except ProcessLookupError:
                    print(f"⚠️ Process {pid} already dead")
                except Exception as e:
                    print(f"⚠️ Error killing PID {pid}: {e}")

        except subprocess.CalledProcessError:
            print(f"⚠️ No processes found for {script}")
        except Exception as e:
            print(f"⚠️ Unexpected error checking {script}: {e}")

def main():
    stop_cowrie()
    kill_trap_scripts()

if __name__ == "__main__":
    main()
