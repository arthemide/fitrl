import os

from datasets import Dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

from fitrl.config import BASE_MODEL, LORA_RANK


def run_train(
    data_dir: str = "data/processed",
    output_dir: str = "output/sft",
    base_model: str = BASE_MODEL,
    lora_rank: int = LORA_RANK,
) -> None:
    space_id = os.getenv("TRACKIO_SPACE_ID")
    if space_id:
        import trackio

        trackio.init(project="fitrl-sft", space_id=space_id)

    train_dataset = Dataset.from_json(f"{data_dir}/train.jsonl")
    val_dataset = Dataset.from_json(f"{data_dir}/val.jsonl")

    lora_alpha = lora_rank * 2
    peft_config = LoraConfig(
        r=lora_rank,
        lora_alpha=lora_alpha,
        target_modules=["q_proj", "v_proj"],
        lora_dropout=0.05,
        task_type="CAUSAL_LM",
        rank_pattern={"default": lora_rank},
        alpha_pattern={"default": lora_alpha},
    )

    training_args = SFTConfig(
        output_dir=output_dir,
        max_length=256,
        num_train_epochs=3,
        per_device_train_batch_size=4,
        learning_rate=2e-4,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        report_to="trackio" if space_id else "none",
    )

    trainer = SFTTrainer(
        model=base_model,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        peft_config=peft_config,
        args=training_args,
    )

    trainer.train()
    trainer.save_model(output_dir)
