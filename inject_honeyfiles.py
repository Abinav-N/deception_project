import hashlib
import os
import pickle
from pathlib import Path

# ✅ Path to Cowrie's real fs.pickle
fs_pickle_path = Path("cowrie/src/cowrie/data/fs.pickle")
assert os.path.exists(fs_pickle_path), f"fs.pickle path does not exist: {fs_pickle_path}"
print(f"Using fs.pickle at: {fs_pickle_path}")

# ✅ Load the existing fake filesystem
with open(fs_pickle_path, "rb") as f:
    fs = pickle.load(f)
print(f"Type of fs after load: {type(fs)}")
if isinstance(fs, list):
    print(f"List length: {len(fs)}")
    print(f"First element type: {type(fs[0])}")
    print(f"First element preview: {repr(fs[0])[:500]}")
elif isinstance(fs, dict):
    print("Top-level keys:", fs.keys())
else:
    print("fs is something unexpected:", repr(fs)[:500])

# ✅ Check if it's list or dict
if isinstance(fs, list):
    print("fs.pickle loaded as list, taking first element")
    fs = fs[0]
elif isinstance(fs, dict):
    print("fs.pickle loaded as dict")
else:
    raise TypeError(f"Unexpected type for fs: {type(fs)}")

# ✅ Make sure root structure is correct
if "/" not in fs:
    fs["/"] = {"type": "directory", "entries": {}}

root_entries = fs["/"]["entries"]  # Cowrie root entries

# ✅ Helper to create directories
def create_fake_dir(path):
    parts = path.strip("/").split("/")
    current = root_entries
    for part in parts:
        current = current.setdefault(part, {"type": "directory", "entries": {}})["entries"]

# ✅ Helper to create files
def create_fake_file(path, content="FAKE CONTENT"):
    parts = path.strip("/").split("/")
    current = root_entries
    for part in parts[:-1]:
        current = current.setdefault(part, {"type": "directory", "entries": {}})["entries"]
    filename = parts[-1]
    sha256 = hashlib.sha256(content.encode()).hexdigest()
    downloads_dir = Path("/home/abinav/deception_project/cowrie/share/cowrie/downloads")
    downloads_dir.mkdir(parents=True, exist_ok=True)
    with open(downloads_dir / sha256, "w") as f:
        f.write(content)
    current[filename] = {
        "type": "file",
        "size": len(content),
        "sha256": sha256,
        "permissions": "rw-r--r--",
        "uid": 0,
        "gid": 0
    }
    print(f"[+] Injected: {path}")

print("🔧 Injecting fake files and directories into Cowrie fs...")

# ✅ Fake directories and files
create_fake_dir("/root/secrets")
create_fake_file("/root/secrets/passwords.txt", "root:toor123")
create_fake_file("/root/secrets/aws.txt", "AKIAFAKEKEY123456:SECRETKEYEXAMPLE")
create_fake_file("/root/notes.txt", "Remind self to backup secrets.")
create_fake_file("/root/.bashrc", "# .bashrc\nalias ll='ls -la'")

create_fake_dir("/home/admin/.ssh")
create_fake_file("/home/admin/credentials.txt", "admin:admin@123")
create_fake_file("/home/admin/.ssh/id_rsa", "PRIVATEKEY-FAKE-123456")
create_fake_file("/home/admin/.ssh/config", "Host github.com\n  User git")
create_fake_file("/home/admin/notes.txt", "Set up Jenkins before Friday.")

create_fake_dir("/etc")
create_fake_file("/etc/aws_keys.txt", "FAKE_AWS_KEY=AKIAEXAMPLE123")

create_fake_dir("/var/db")
create_fake_file("/var/db/db_backup.sql", "-- SQL DUMP FAKE START --\nDROP TABLE users;")

create_fake_dir("/opt/secrets")
create_fake_file("/opt/secrets/api_config.json", '{"api_key":"1234-FAKE-5678","auth":"token"}')

create_fake_dir("/var/log")
create_fake_file("/var/log/syslog", "Jan 1 00:00:01 kernel: system booted")

# ✅ Save updated filesystem
with open(fs_pickle_path, "wb") as f:
    pickle.dump(fs, f)

print("✅ Honeyfiles and fake environment successfully injected.")
for entry in fs["/"]["entries"]:
    print(" -", entry)
