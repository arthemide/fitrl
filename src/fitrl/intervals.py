"""Sync HR zone boundaries from intervals.icu into the athlete profile.

Auth is HTTP Basic with the literal username ``API_KEY`` and the personal API
key as password (intervals.icu Settings -> Developer).
"""

import base64
import json
import os
import urllib.request
from urllib.error import HTTPError

from dotenv import load_dotenv

from fitrl.config import load_athlete, save_athlete

BASE_URL = "https://intervals.icu/api/v1"
RUN_TYPES = {"Run", "VirtualRun", "TrailRun"}


def _auth_header(api_key: str) -> str:
    token = base64.b64encode(f"API_KEY:{api_key}".encode()).decode()
    return f"Basic {token}"


def fetch_athlete(api_key: str, athlete_id: str) -> dict:
    request = urllib.request.Request(
        f"{BASE_URL}/athlete/{athlete_id}",
        headers={
            "Authorization": _auth_header(api_key),
            "Accept": "application/json",
            "User-Agent": "fitrl/0.1",
        },
    )
    try:
        with urllib.request.urlopen(request) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(
            f"intervals.icu returned HTTP {error.code}: {error.reason}"
        ) from error


def fetch_run_hr_zones(api_key: str, athlete_id: str) -> list[int]:
    """Return the running HR zone upper bounds in bpm (5 values, Z1..Z5)."""
    athlete = fetch_athlete(api_key, athlete_id)
    for settings in athlete.get("sportSettings", []):
        if RUN_TYPES.intersection(settings.get("types", [])):
            return settings["hr_zones"]
    raise RuntimeError("No Run sport settings found for this athlete")


def run_zones() -> None:
    """Fetch zones from intervals.icu and update the athlete profile file."""
    from rich import print

    load_dotenv()
    api_key = os.getenv("INTERVALS_API_KEY")
    if not api_key:
        raise RuntimeError("INTERVALS_API_KEY env var is not set")

    profile = load_athlete()
    zones = fetch_run_hr_zones(api_key, profile.intervals_athlete_id)
    print(f"intervals.icu Run HR zones (bpm): {zones}")
    if zones == profile.run_hr_zones:
        print("[green]athlete.json is already in sync.[/green]")
        return
    profile.run_hr_zones = zones
    save_athlete(profile)
    print("[yellow]Updated run_hr_zones in athlete.json.[/yellow]")
