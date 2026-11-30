import modal

from fitrl.config import BASE_MODEL, LORA_RANK

app = modal.App("fitrl")

PROCESSED_DIR = "/data/processed"
OUTPUT_DIR = "/checkpoints/sft"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_sync()
    .add_local_dir("src/fitrl", remote_path="/root/fitrl")
)

checkpoints_volume = modal.Volume.from_name("fitrl-checkpoints", create_if_missing=True)
data_volume = modal.Volume.from_name("fitrl-data", create_if_missing=True)


@app.function(
    image=image,
    gpu="T4",
    timeout=60 * 60,
    volumes={"/checkpoints": checkpoints_volume, "/data": data_volume},
    secrets=[
        modal.Secret.from_name("hf-token"),
        modal.Secret.from_name("trackio-space-id"),
    ],
)
def run(base_model: str = BASE_MODEL, lora_rank: int = LORA_RANK) -> None:
    import sys
    from pathlib import Path

    if not Path(f"{PROCESSED_DIR}/train.jsonl").exists():
        raise FileNotFoundError(
            f"{PROCESSED_DIR}/train.jsonl not found in the fitrl-data volume. "
            "Upload the dataset first: make upload-data"
        )

    sys.path.insert(0, "/root")
    from fitrl.train import run_train

    run_train(
        data_dir=PROCESSED_DIR,
        output_dir=OUTPUT_DIR,
        base_model=base_model,
        lora_rank=lora_rank,
    )
    checkpoints_volume.commit()
