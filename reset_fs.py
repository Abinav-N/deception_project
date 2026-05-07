import pickle
from pathlib import Path

fs_pickle_path = Path("cowrie/src/cowrie/data/fs.pickle")

# ✅ Rebuild a minimal FS structure
fs = {
    "/": {
        "type": "directory",
        "entries": {}
    }
}

# ✅ Save it
with open(fs_pickle_path, "wb") as f:
    pickle.dump(fs, f)

print(f"✅ New minimal fs.pickle written to: {fs_pickle_path}")
