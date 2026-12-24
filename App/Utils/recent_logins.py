import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGIN_HISTORY_PATH = DATA_DIR / "recent_logins.json"

MAX_RECENT_LOGINS = 8


def load_recent_logins() -> list:
    if not LOGIN_HISTORY_PATH.exists():
        return []

    try:
        with open(LOGIN_HISTORY_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)

        recent_logins = data.get("recent_logins", [])

        if not isinstance(recent_logins, list):
            return []

        return [identifier for identifier in recent_logins if isinstance(identifier, str) and identifier.strip()]

    except (json.decoder.JSONDecodeError, OSError):
        return []

def save_recent_logins(identifier: str) -> None:
    identifier = identifier.strip()

    if not identifier:
        return

    recent_logins = load_recent_logins()

    recent_logins = [item for item in recent_logins if item.casefold() != identifier.casefold()]

    recent_logins.insert(0, identifier)

    recent_logins = recent_logins[:MAX_RECENT_LOGINS]

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(LOGIN_HISTORY_PATH, "w", encoding="utf-8") as file:
        json.dump({"recent_logins": recent_logins}, file, indent=4)