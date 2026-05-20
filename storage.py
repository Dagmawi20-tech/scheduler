import json, os

FILE = "calendar.json"

def load_events():
    if not os.path.exists(FILE):
        return []
    with open(FILE) as f:
        return json.load(f)

def save_events(events):
    with open(FILE, "w") as f:
        json.dump(events, f, indent=2)