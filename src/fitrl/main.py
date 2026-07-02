import typer

from fitrl import annotate as annotate_module
from fitrl import dataset as dataset_module
from fitrl import intervals as intervals_module
from fitrl import parse as parse_module
from fitrl import split as split_module
from fitrl import train as train_module
from fitrl.config import BASE_MODEL, LORA_RANK

app = typer.Typer()


@app.command()
def zones() -> None:
    """Sync HR zones from intervals.icu into athlete.json."""
    intervals_module.run_zones()


@app.command()
def parse() -> None:
    """Parse raw .fit files into data/processed/output.csv."""
    parse_module.run_parse()


@app.command()
def annotate() -> None:
    """Interactively review and correct session labels."""
    annotate_module.run_annotate()


@app.command()
def split() -> None:
    """Build chronological train/val/test day splits."""
    split_module.run_split()


@app.command()
def dataset() -> None:
    """Build prompt/completion JSONL datasets from the splits."""
    dataset_module.run_dataset()


@app.command()
def train(
    data_dir: str = typer.Option(
        "data/processed", help="Directory with train/val JSONL files."
    ),
    output_dir: str = typer.Option(
        "output/sft", help="Directory to save the trained model."
    ),
    base_model: str = typer.Option(BASE_MODEL, help="Base model to fine-tune."),
    lora_rank: int = typer.Option(LORA_RANK, help="LoRA rank."),
) -> None:
    """Run SFT training."""
    train_module.run_train(
        data_dir=data_dir,
        output_dir=output_dir,
        base_model=base_model,
        lora_rank=lora_rank,
    )


if __name__ == "__main__":
    app()
