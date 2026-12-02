import os
import json
from pathlib import Path

SECRETS_FILE = Path(__file__).parent / "../secrets.json"

def get_secret(key):
    # GitHub Actions environment variable takes priority
    value = os.getenv(key)

    if value:
        return value

    # Otherwise, load from local secrets.json
    if SECRETS_FILE.exists():
        with open(SECRETS_FILE, "r") as file:
            secrets = json.load(file)

        if key in secrets:
            return secrets[key]

    raise ValueError(f"Missing API key: {key}")