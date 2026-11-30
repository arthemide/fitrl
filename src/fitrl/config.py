from pathlib import Path

from pydantic import BaseModel

ATHLETE_JSON = Path("athlete.json")
ATHLETE_TEMPLATE = Path("athlete.json.template")

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
ANNOTATIONS_DIR = Path("data/annotations")
OUTPUT_CSV = PROCESSED_DIR / "output.csv"
SAMPLE_CSV = PROCESSED_DIR / "sample.csv"
ANNOTATIONS_CSV = ANNOTATIONS_DIR / "annotations.csv"

SAMPLE_RATIO = 0.20
ZONE_COLS = ["pct_z1", "pct_z2", "pct_z3", "pct_z4", "pct_z5"]
LABEL_MAP = {"e": "easy", "h": "hard", "r": "rest", "t": "training"}


TRAIN_FRAC = 0.60
VAL_FRAC = 0.20
# Reward looks up to 4 sessions ahead (parse.py: sessions[i + 1 : i + 5]),
# so the 4 sessions just before a boundary are contaminated and get dropped.
EMBARGO_SESSIONS = 4

# Experiment knobs
WINDOW = 5
BASE_MODEL = "meta-llama/Llama-3.2-3B-Instruct"
LORA_RANK = 8


class AthleteProfile(BaseModel):
    hr_max: int
    # Z1..Z5 HR zone upper bounds (bpm); refresh with `fitrl zones`.
    run_hr_zones: list[int]
    intervals_athlete_id: str


def load_athlete(path: Path = ATHLETE_JSON) -> AthleteProfile:
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Copy {ATHLETE_TEMPLATE} to {path} "
            "and fill in your values."
        )
    return AthleteProfile.model_validate_json(path.read_text())


def save_athlete(profile: AthleteProfile, path: Path = ATHLETE_JSON) -> None:
    path.write_text(profile.model_dump_json(indent=2) + "\n")
