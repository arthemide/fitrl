.SILENT:
.DEFAULT_GOAL: help

help:
	echo "Please use \`make \033[36m<target>\033[0m\`"
	echo "\t where \033[36m<target>\033[0m is one of"
	grep -E '^\.PHONY: [a-zA-Z_-]+ .*?## .*$$' $(MAKEFILE_LIST) \
		| sort | awk 'BEGIN {FS = "(: |##)"}; {printf "• \033[36m%-30s\033[0m %s\n", $$2, $$3}'

.PHONY: lint ## 🕵  Run lint
lint: setup-dev
	uv run ruff check . --fix
	uv run ruff format .
	make check

.PHONY: check ## 🕵  Run check
check: setup-dev
	uv run ruff check .
	uv run ty check

.PHONY: setup ## 🔧 Setup packages
setup:
	uv sync --frozen

.PHONY: setup-dev ## 🔧 Setup only dev group
setup-dev:
	uv sync --frozen --group dev

.PHONY: zones ## ❤️  Sync HR zones from intervals.icu into athlete.json
zones:
	uv run fitrl zones

.PHONY: parse ## 🏃 Parse .fit files → data/processed/output.csv
parse:
	uv run fitrl parse

.PHONY: annotate ## ✍️  Interactive session annotation
annotate:
	uv run fitrl annotate

.PHONY: split ## 🪓 Split data before training
split:
	uv run fitrl split

.PHONY: dataset ## 📦 Build SFT dataset
dataset:
	uv run fitrl dataset

.PHONY: train ## 🚀 Run SFT training locally
train:
	uv run fitrl train

.PHONY: upload-data ## ⬆️  Upload data/processed to the Modal fitrl-data volume
upload-data:
	uv run modal volume put fitrl-data data/processed /processed --force

.PHONY: train-modal ## ☁️  Run SFT training on Modal
train-modal: upload-data
	uv run modal run src/fitrl/modal_runner.py::run
