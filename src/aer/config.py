"""Project settings: paths and the Comtrade API key.

The key is read from the environment variable COMTRADE_API_KEY:
- on your computer: put it in a `.env` file (see .env.example)
- on GitHub Actions: add it as a repository secret with the same name
It is never written in the code and never printed.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"

load_dotenv(ROOT / ".env")  # does nothing if the file doesn't exist


def get_api_key() -> str:
    key = os.getenv("COMTRADE_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "COMTRADE_API_KEY is missing. Locally: copy .env.example to .env and fill it in. "
            "On GitHub: add a repository secret named COMTRADE_API_KEY."
        )
    return key
